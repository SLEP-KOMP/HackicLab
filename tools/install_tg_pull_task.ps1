#Requires -Version 7.0
<#
.SYNOPSIS
    Планировщик Windows: забирать отчёты HackicLab из Telegram без участия человека.

.DESCRIPTION
    Регистрирует задачу «HackicLab Telegram pull»: запуск при входе в систему и
    повтор каждые N минут, только когда есть сеть. Скрипт
    tools\tg_pull.py --once читает токен из .env, скачивает новые отчёты в
    reports\ и отвечает боту. Окно консоли не появляется: используется pythonw.

.EXAMPLE
    pwsh tools\install_tg_pull_task.ps1
    pwsh tools\install_tg_pull_task.ps1 -Minutes 15
    pwsh tools\install_tg_pull_task.ps1 -Remove
#>
param(
    [int]$Minutes = 10,
    [switch]$Remove
)

$ErrorActionPreference = 'Stop'
$taskName = 'HackicLab Telegram pull'
$root = Split-Path -Parent $PSScriptRoot
$script = Join-Path $root 'tools\tg_pull.py'

if ($Remove) {
    $existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
    if ($null -eq $existing) {
        Write-Output "Задача «$taskName» не найдена — удалять нечего."
        exit 0
    }
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    Write-Output "Задача «$taskName» удалена."
    exit 0
}

if (-not (Test-Path -LiteralPath $script)) {
    throw "Не найден $script"
}
if ($Minutes -lt 1) {
    throw "Интервал должен быть не меньше минуты."
}

$python = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $python) {
    $python = (Get-Command python.exe -ErrorAction Stop).Source
}

$action = New-ScheduledTaskAction -Execute $python `
    -Argument "`"$script`" --once" -WorkingDirectory $root

$trigger = New-ScheduledTaskTrigger -AtLogOn
$repetition = (New-ScheduledTaskTrigger -Once -At (Get-Date) `
    -RepetitionInterval (New-TimeSpan -Minutes $Minutes) `
    -RepetitionDuration (New-TimeSpan -Days 3650)).Repetition
$trigger.Repetition = $repetition

$settings = New-ScheduledTaskSettingsSet `
    -RunOnlyIfNetworkAvailable `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 5) `
    -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger `
    -Settings $settings -Force `
    -Description 'HackicLab: приём отчётов из Telegram (tools/tg_pull.py) только при наличии сети.' | Out-Null

Write-Output "Задача «$taskName» зарегистрирована."
Write-Output "  программа: $python"
Write-Output "  аргументы: `"$script`" --once"
Write-Output "  запуск: при входе в систему, повтор каждые $Minutes мин"
Write-Output "  условие: только при доступной сети"
Write-Output "Отчёты складываются в $root\reports"
Write-Output "Журнал запусков: $root\reports\tg_pull.log"
