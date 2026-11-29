"""Тесты параметров сетевой загрузки: аргументы драйвера, стек, проверка."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge import netboot as nb


class ArgumentsTests(unittest.TestCase):
    def test_default_mode_enables_both(self):
        args = nb.driver_arguments(nb.NetbootConfig(enabled=True))
        self.assertEqual(args.split()[0], "pxe")
        self.assertIn("http", args.split())

    def test_pxe_only(self):
        args = nb.driver_arguments(nb.NetbootConfig(enabled=True, protocol="pxe"))
        self.assertIn("pxe", args.split())
        self.assertNotIn("http", args.split())

    def test_https_only(self):
        args = nb.driver_arguments(nb.NetbootConfig(
            enabled=True, protocol="http", https_only=True,
            uri="https://pxe.lan/r/recovery.dmg"))
        self.assertIn("https", args.split())
        self.assertIn("uri:https://pxe.lan/r/recovery.dmg", args)
        self.assertNotIn(" pxe", args)

    def test_ipv4_only(self):
        args = nb.driver_arguments(nb.NetbootConfig(enabled=True, ipv6=False))
        self.assertIn("ipv4", args.split())
        self.assertNotIn("ipv6", args.split())

    def test_static_address(self):
        cfg = nb.NetbootConfig(enabled=True, protocol="http",
                               uri="http://10.0.0.5/r.dmg", mac="AA:BB:CC:DD:EE:FF",
                               ip="10.0.0.5", mask="255.255.255.0",
                               gateway="10.0.0.1", dns="8.8.8.8 1.1.1.1")
        args = nb.driver_arguments(cfg)
        self.assertIn('static4:aabbccddeeff="10.0.0.5,255.255.255.0,10.0.0.1,8.8.8.8 1.1.1.1"', args)

    def test_certificate_is_embedded(self):
        pem = "-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----"
        args = nb.driver_arguments(nb.NetbootConfig(
            enabled=True, protocol="http", cert_pem=pem))
        self.assertIn('enroll-cert="-----BEGIN CERTIFICATE-----', args)

    def test_aux_flag(self):
        args = nb.driver_arguments(nb.NetbootConfig(enabled=True, aux=True))
        self.assertIn("aux", args.split())

    def test_uri_ignored_without_http(self):
        cfg = nb.NetbootConfig(enabled=True, protocol="pxe",
                               uri="http://pxe.lan/x.efi")
        self.assertNotIn("uri:", nb.driver_arguments(cfg))


class DriversTests(unittest.TestCase):
    def test_plugin_always_last(self):
        for protocol in nb.PROTOCOLS:
            names = nb.drivers(nb.NetbootConfig(enabled=True, protocol=protocol))
            self.assertEqual(names[-1], "OpenNetworkBoot.efi")

    def test_pxe_has_no_http_stack(self):
        names = nb.drivers(nb.NetbootConfig(enabled=True, protocol="pxe"))
        self.assertIn("UefiPxeBcDxe.efi", names)
        self.assertNotIn("HttpBootDxe.efi", names)
        self.assertNotIn("TlsDxe.efi", names)

    def test_https_needs_tls_and_http(self):
        names = nb.drivers(nb.NetbootConfig(enabled=True, protocol="http"))
        for needed in ("TcpDxe.efi", "DnsDxe.efi", "HttpDxe.efi",
                       "HttpUtilitiesDxe.efi", "HttpBootDxe.efi", "TlsDxe.efi"):
            self.assertIn(needed, names)

    def test_no_duplicates(self):
        names = nb.drivers(nb.NetbootConfig(enabled=True))
        self.assertEqual(len(names), len(set(names)))

    def test_ipv4_only_skips_v6(self):
        names = nb.drivers(nb.NetbootConfig(enabled=True, ipv6=False))
        self.assertNotIn("Ip6Dxe.efi", names)

    def test_snp_before_plugin(self):
        names = nb.drivers(nb.NetbootConfig(enabled=True))
        self.assertLess(names.index("SnpDxe.efi"), names.index("OpenNetworkBoot.efi"))


class ValidationTests(unittest.TestCase):
    def test_clean_config_has_no_errors(self):
        self.assertEqual(nb.validate(nb.NetbootConfig(enabled=True)), [])

    def test_bad_uri(self):
        errors = nb.validate(nb.NetbootConfig(enabled=True, uri="pxe.lan/x.dmg"))
        self.assertTrue(any("http://" in e for e in errors))

    def test_https_only_with_http_uri(self):
        errors = nb.validate(nb.NetbootConfig(
            enabled=True, protocol="http", https_only=True,
            uri="http://pxe.lan/x.dmg"))
        self.assertTrue(any("https://" in e for e in errors))

    def test_uri_with_pxe_only(self):
        errors = nb.validate(nb.NetbootConfig(
            enabled=True, protocol="pxe", uri="http://pxe.lan/x.efi"))
        self.assertTrue(any("HTTP(S) Boot отключён" in e for e in errors))

    def test_partial_static(self):
        errors = nb.validate(nb.NetbootConfig(enabled=True, mac="AA:BB:CC:DD:EE:FF"))
        self.assertTrue(any("MAC, IP, маска и шлюз" in e for e in errors))

    def test_bad_ip(self):
        errors = nb.validate(nb.NetbootConfig(
            enabled=True, mac="AABBCCDDEEFF", ip="10.0.0.300",
            mask="255.255.255.0", gateway="10.0.0.1"))
        self.assertTrue(any("неверный IP" in e for e in errors))

    def test_bad_mac(self):
        errors = nb.validate(nb.NetbootConfig(
            enabled=True, mac="AABBCC", ip="10.0.0.5",
            mask="255.255.255.0", gateway="10.0.0.1"))
        self.assertTrue(any("12 hex" in e for e in errors))

    def test_cert_with_pxe_only(self):
        errors = nb.validate(nb.NetbootConfig(
            enabled=True, protocol="pxe", cert_pem="-----BEGIN CERTIFICATE-----"))
        self.assertTrue(any("только для HTTPS" in e for e in errors))

    def test_mac_normalisation(self):
        self.assertEqual(nb.normalize_mac("AA-BB-CC-DD-EE-FF"), "aabbccddeeff")
        self.assertEqual(nb.normalize_mac("aabb.ccdd.eeff"), "aabbccddeeff")


class InstructionsTests(unittest.TestCase):
    def test_http_instructions_mention_uri_and_cert(self):
        text = nb.server_instructions(nb.NetbootConfig(
            enabled=True, protocol="http", uri="https://pxe.lan/r.dmg",
            https_only=True))
        self.assertIn("https://pxe.lan/r.dmg", text)
        self.assertIn("chunklist", text)
        self.assertIn("enroll-cert", text)
        self.assertIn("dhcp-option=67", text)

    def test_pxe_instructions_have_no_http_boot_line(self):
        text = nb.server_instructions(nb.NetbootConfig(enabled=True, protocol="pxe"))
        self.assertIn("dhcp-boot", text)
        self.assertNotIn("для HTTP Boot", text)

    def test_static_note(self):
        text = nb.server_instructions(nb.NetbootConfig(
            enabled=True, mac="aabbccddeeff", ip="10.0.0.5",
            mask="255.255.255.0", gateway="10.0.0.1"))
        self.assertIn("static4", text)


if __name__ == "__main__":
    unittest.main()
