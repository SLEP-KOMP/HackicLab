"""Тесты локального приёма отчётов из Telegram (tools/tg_pull.py).

Проверяется главное: файл отчёта проверяется схемой, аккаунт отправителя не
сохраняется, команды получают ответ, смещение не откатывается назад.
Сеть не используется — Bot API подменяется заглушкой.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]


def load_module():
    spec = importlib.util.spec_from_file_location(
        "tg_pull", ROOT / "tools" / "tg_pull.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tg = load_module()


def report(**overrides) -> dict:
    data = {
        "schema": 1,
        "app": {"name": "HackicLab", "version": "1.6.0.0", "build": 0,
                "host_os": "windows", "language": "ru"},
        "hardware": {"platform": "laptop", "cpu": {"name": "i5-8350U"}},
        "target": {"macos": "Sequoia"},
        "result": {"outcome": "ok"},
        "anon": {"hardware_key": "abcdef1234567890"},
    }
    data.update(overrides)
    return data


class FakeApi:
    def __init__(self, responses=None):
        self.calls: list[tuple[str, dict]] = []
        self.responses = responses or {}

    def __call__(self, token, method, params=None, timeout=None):
        self.calls.append((method, dict(params or {})))
        return self.responses.get(method, True)

    def messages(self) -> list[str]:
        return [params["text"] for method, params in self.calls
                if method == "sendMessage"]


class SafeNameTests(unittest.TestCase):
    def test_path_is_stripped(self):
        self.assertEqual(tg.safe_name("../../etc/passwd"), "passwd")
        self.assertEqual(tg.safe_name(r"C:\Temp\x\report.json"), "report.json")

    def test_cyrillic_is_kept(self):
        self.assertEqual(tg.safe_name("Отчёт о железе.json"), "Отчёт о железе.json")

    def test_bad_characters_are_replaced(self):
        self.assertEqual(tg.safe_name('a<b>c:"d".json'), "a_b_c_d_.json")

    def test_empty_falls_back(self):
        self.assertEqual(tg.safe_name("", "report.json"), "report.json")

    def test_long_name_is_cut(self):
        name = tg.safe_name("x" * 200 + ".json")
        self.assertLessEqual(len(name), tg.NAME_LIMIT)
        self.assertTrue(name.endswith(".json"))


class CheckReportTests(unittest.TestCase):
    def test_good_report(self):
        key, problems = tg.check_report(report())
        self.assertEqual(problems, [])
        self.assertEqual(key, "abcdef12")

    def test_wrong_schema(self):
        _key, problems = tg.check_report(report(schema=99))
        self.assertTrue(any("схема" in item for item in problems))

    def test_extra_field(self):
        data = report()
        data["hardware"]["serial"] = "C02X"
        _key, problems = tg.check_report(data)
        self.assertTrue(any("serial" in item for item in problems))

    def test_not_a_report(self):
        with self.assertRaises(ValueError):
            tg.read_report(Path("nope.json"))


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.reports = Path(self.tmp.name)
        self.api = FakeApi()
        self.state = {"offset": 0, "received": 0}

    def tearDown(self):
        self.tmp.cleanup()

    def update(self, **overrides):
        message = {
            "message_id": 77,
            "date": 1767000000,
            "chat": {"id": 555},
            "from": {"id": 42, "username": "someone", "first_name": "Ivan"},
            "document": {"file_id": "file-1", "file_name": "report.json",
                         "file_size": 300},
        }
        message.update(overrides)
        return {"update_id": 900, "message": message}

    def test_valid_report_is_saved_and_confirmed(self):
        payload = report()
        with mock.patch.object(tg, "download",
                               side_effect=lambda token, file_id, dest, api=None:
                               (dest.parent.mkdir(parents=True, exist_ok=True),
                                dest.write_text(json.dumps(payload), encoding="utf-8"),
                                dest.stat().st_size)[-1]):
            entry = tg.handle_update(self.update(), "token", self.reports,
                                     self.state, api=self.api)

        valid = list((self.reports / "valid").glob("*.json"))
        self.assertEqual(len(valid), 1)
        self.assertEqual(json.loads(valid[0].read_text(encoding="utf-8")), payload)
        self.assertEqual(self.state["received"], 1)
        self.assertEqual(entry["hardware_key"], "abcdef12")
        self.assertEqual(len(self.api.messages()), 1)
        self.assertIn("номер 1", self.api.messages()[0])

    def test_metadata_has_no_account(self):
        with mock.patch.object(tg, "download",
                               side_effect=lambda token, file_id, dest, api=None:
                               (dest.parent.mkdir(parents=True, exist_ok=True),
                                dest.write_text(json.dumps(report()), encoding="utf-8"),
                                10)[-1]):
            tg.handle_update(self.update(), "token", self.reports,
                             self.state, api=self.api)
        index = (self.reports / "index.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("someone", index)
        self.assertNotIn("Ivan", index)
        self.assertNotIn("555", index)
        self.assertIn('"message_id": 77', index)

    def test_broken_json_is_rejected(self):
        with mock.patch.object(tg, "download",
                               side_effect=lambda token, file_id, dest, api=None:
                               (dest.parent.mkdir(parents=True, exist_ok=True),
                                dest.write_text("{not json", encoding="utf-8"),
                                9)[-1]):
            entry = tg.handle_update(self.update(), "token", self.reports,
                                     self.state, api=self.api)
        self.assertTrue(entry["problems"])
        self.assertFalse((self.reports / "valid").exists())
        self.assertIn("не отчёт", self.api.messages()[0])

    def test_not_json_suffix_is_rejected(self):
        with mock.patch.object(tg, "download",
                               side_effect=lambda token, file_id, dest, api=None:
                               (dest.parent.mkdir(parents=True, exist_ok=True),
                                dest.write_bytes(b"x"), 1)[-1]):
            entry = tg.handle_update(
                self.update(document={"file_id": "f", "file_name": "log.txt"}),
                "token", self.reports, self.state, api=self.api)
        self.assertEqual(entry["problems"], ["это не .json"])

    def test_download_failure_is_reported(self):
        with mock.patch.object(tg, "download", side_effect=tg.ApiError("нет сети")):
            entry = tg.handle_update(self.update(), "token", self.reports,
                                     self.state, api=self.api)
        self.assertEqual(entry["problems"], ["нет сети"])
        self.assertIn("ещё раз", self.api.messages()[0])


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.reports = Path(self.tmp.name)
        self.api = FakeApi()
        self.state = {"offset": 0, "received": 0}

    def tearDown(self):
        self.tmp.cleanup()

    def test_help_mentions_report_command(self):
        update = {"update_id": 1, "message": {
            "message_id": 1, "date": 1, "chat": {"id": 5}, "text": "/help"}}
        entry = tg.handle_update(update, "token", self.reports, self.state,
                                 api=self.api)
        self.assertEqual(entry["command"], "help")
        self.assertIn("/report", self.api.messages()[0])

    def test_command_with_username_suffix(self):
        update = {"update_id": 1, "message": {
            "message_id": 1, "date": 1, "chat": {"id": 5},
            "text": "/report@hackiclab_bot"}}
        tg.handle_update(update, "token", self.reports, self.state, api=self.api)
        self.assertIn("Сохранить JSON", self.api.messages()[0])

    def test_plain_text_is_ignored(self):
        update = {"update_id": 1, "message": {
            "message_id": 1, "date": 1, "chat": {"id": 5}, "text": "привет"}}
        self.assertIsNone(tg.handle_update(update, "token", self.reports,
                                           self.state, api=self.api))
        self.assertEqual(self.api.calls, [])

    def test_thread_is_kept_for_forum_topic(self):
        update = {"update_id": 1, "message": {
            "message_id": 1, "date": 1, "chat": {"id": 5},
            "message_thread_id": 12, "text": "/start"}}
        tg.handle_update(update, "token", self.reports, self.state, api=self.api)
        self.assertEqual(self.api.calls[0][1]["message_thread_id"], 12)


class StateTests(unittest.TestCase):
    def test_offset_and_counter_survive_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            tg.save_state(path, {"offset": 123, "received": 4})
            self.assertEqual(tg.load_state(path),
                             {"offset": 123, "received": 4})

    def test_missing_state_is_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(tg.load_state(Path(tmp)),
                             {"offset": 0, "received": 0})

    def test_broken_state_is_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "state.json").write_text("{oops", encoding="utf-8")
            self.assertEqual(tg.load_state(path)["offset"], 0)

    def test_pull_once_moves_offset(self):
        api = FakeApi({"getUpdates": [
            {"update_id": 5, "message": {"message_id": 5, "date": 1,
                                         "chat": {"id": 1}, "text": "/help"}},
        ]})
        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp)
            tg.pull_once("token", reports, api=api)
            state = tg.load_state(reports)
        self.assertEqual(state["offset"], 6)
        self.assertEqual(len(api.messages()), 1)


class WatchTests(unittest.TestCase):
    def test_next_delay_grows_and_caps(self):
        self.assertEqual(tg.next_delay(1), 15)
        self.assertEqual(tg.next_delay(2), 30)
        self.assertEqual(tg.next_delay(3), 60)
        self.assertLessEqual(tg.next_delay(30), 300)

    def test_network_error_is_retried_but_api_error_is_not(self):
        self.assertTrue(tg._is_network_error(
            tg.ApiError("нет связи с Telegram: timed out")))
        self.assertFalse(tg._is_network_error(
            tg.ApiError("Bad Request: chat not found")))

    def test_watch_waits_for_network_and_resumes(self):
        def offline(token, method, params=None, timeout=None):
            raise tg.ApiError("нет связи с Telegram: network is unreachable")

        def stop(_seconds):
            raise KeyboardInterrupt

        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(tg.time, "sleep", side_effect=stop):
            with self.assertRaises(KeyboardInterrupt):
                tg.watch("token", Path(tmp), api=offline)

    def test_watch_does_not_hide_api_errors(self):
        def broken(token, method, params=None, timeout=None):
            raise tg.ApiError("Bad Request: chat not found")

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(tg.ApiError):
                tg.watch("token", Path(tmp), api=broken)

    def test_once_flag_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(tg, "find_token", return_value="token"), \
                mock.patch.object(tg, "pull_once", return_value=0) as pull:
            code = tg.main(["--once", "--reports", tmp])
        self.assertEqual(code, 0)
        self.assertEqual(pull.call_count, 1)

    def test_once_retries_network_error(self):
        calls = []

        def flaky(token, reports, api=None):
            calls.append(1)
            if len(calls) < 3:
                raise tg.ApiError("нет связи с Telegram: network is unreachable")
            return 1

        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(tg, "find_token", return_value="token"), \
                mock.patch.object(tg, "pull_once", side_effect=flaky), \
                mock.patch.object(tg.time, "sleep") as sleep:
            code = tg.main(["--once", "--reports", tmp])
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 3)
        self.assertEqual(sleep.call_count, 2)

    def test_once_still_reports_api_errors(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(tg, "find_token", return_value="token"), \
                mock.patch.object(tg, "pull_once",
                                  side_effect=tg.ApiError("Unauthorized")), \
                mock.patch.object(tg.time, "sleep") as sleep:
            code = tg.main(["--once", "--reports", tmp])
            journal = (Path(tmp) / "tg_pull.log").read_text(encoding="utf-8")
        self.assertEqual(code, 1)
        sleep.assert_not_called()
        self.assertIn("Unauthorized", journal)

    def test_once_writes_journal(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(tg, "find_token", return_value="token"), \
                mock.patch.object(tg, "pull_once", return_value=0):
            tg.main(["--once", "--reports", tmp])
            journal = (Path(tmp) / "tg_pull.log").read_text(encoding="utf-8")
        self.assertIn("старт", journal)
        self.assertIn("принято отчётов — 0", journal)


class TokenTests(unittest.TestCase):
    def test_env_file_is_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / ".env"
            env.write_text("# comment\nTELEGRAM_BOT_TOKEN=abc123\n"
                           "TELEGRAM_BOT_USERNAME=hackiclab_bot\n", encoding="utf-8")
            values = tg.load_env(env)
        self.assertEqual(values["TELEGRAM_BOT_TOKEN"], "abc123")
        self.assertNotIn("# comment", values)

    def test_missing_token_is_explained(self):
        with mock.patch.dict(tg.os.environ, {}, clear=True), \
                mock.patch.object(tg, "load_env", return_value={}):
            with self.assertRaises(SystemExit) as ctx:
                tg.find_token()
        self.assertIn("TELEGRAM_BOT_TOKEN", str(ctx.exception.code))


if __name__ == "__main__":
    unittest.main()
