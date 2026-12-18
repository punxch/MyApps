import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == "nt", "Windows installer hook")
class MyMouseStartupTests(unittest.TestCase):
    def run_hook(self, value, directory=r"D:\Scoop\apps\mymouse\0.2.0", *, shell="pwsh", **admin):
        template = json.loads((ROOT / "templates/mymouse.scoop.json").read_text())
        manifest = json.loads((ROOT / "bucket/mymouse.json").read_text())
        self.assertEqual(template.get("post_install", []), manifest.get("post_install", []))
        # Match Scoop's dynamic scope. Stub registry, process and installer calls
        # so running the suite cannot change the machine or display a UAC prompt.
        script = r'''
param($InputFile)
$ErrorActionPreference = 'Stop'
$inputData = Get-Content -LiteralPath $InputFile -Raw | ConvertFrom-Json
$dir = $inputData.directory
$manifest = $inputData.manifest
$admin = $inputData.admin
$base = Join-Path ([Environment]::GetFolderPath('ProgramFiles')) 'MyMouse'
$managed = Join-Path $base ('Profiles\' + [Security.Principal.WindowsIdentity]::GetCurrent().User.Value)
$protectedExe = Join-Path $base 'app\mymouse.exe'
$script:installed = $admin.version
$script:updates = 0
$script:warnings = @()
function Write-Warning($Message) { $script:warnings += $Message }
function Test-Path {
    param($LiteralPath, $PathType)
    if ($LiteralPath -ne (Join-Path $managed 'administrator.install') -or $PathType -ne 'Leaf') { throw 'unexpected marker check' }
    return $null -ne $script:installed
}
function Get-Process {
    param($Name, $ErrorAction)
    if ($admin.running) { @{ Path = Join-Path $base 'app\mymouse_settings.exe' } }
}
function Get-TestMyMouse {
    $global:LASTEXITCODE = 0
    if ("$args" -eq '--version') { return "mymouse $script:installed" }
    if ("$args" -ne "--data-dir $managed --json startup status") { throw 'unexpected CLI arguments' }
    @{ enabled = !$admin.disabled; installed = !$admin.custom; executable = $protectedExe } | ConvertTo-Json -Compress
}
function Invoke-TestInstaller {
    if ($args.Count -ne 5 -or "$args" -ne "-NoProfile -File $dir\install-windows.ps1 -Bundle $dir") { throw 'unexpected installer arguments' }
    $script:updates++
    $global:LASTEXITCODE = [int]$admin.exitCode
    if (!$global:LASTEXITCODE -and !$admin.stale) { $script:installed = $manifest.version }
}
Set-Alias -Name $protectedExe -Value Get-TestMyMouse
Set-Alias -Name (Join-Path ([Environment]::SystemDirectory) 'WindowsPowerShell\v1.0\powershell.exe') -Value Invoke-TestInstaller
$script:startupValue = $inputData.value
$script:writes = 0
function Get-ItemProperty {
    param($LiteralPath, $Name, $ErrorAction)
    if ($LiteralPath -ne 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -or $Name -ne 'MyMouse') { throw 'unexpected registry read' }
    return @{ MyMouse = $script:startupValue }
}
function Set-ItemProperty {
    param($LiteralPath, $Name, $Value, $ErrorAction)
    if ($LiteralPath -ne 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -or $Name -ne 'MyMouse') { throw 'unexpected registry write' }
    $script:startupValue = $Value
    $script:writes += 1
}
Invoke-Command ([scriptblock]::Create($manifest.post_install -join "`r`n")) 6>$null
@{value = $script:startupValue; writes = $script:writes; updates = $script:updates; warnings = $script:warnings} | ConvertTo-Json -Compress
'''
        with tempfile.TemporaryDirectory() as directory_path:
            path = Path(directory_path)
            (path / "run.ps1").write_text(script, encoding="utf-8")
            (path / "input.json").write_text(json.dumps({
                "directory": directory, "value": value, "manifest": manifest, "admin": admin,
            }), encoding="utf-8")
            process = subprocess.run([
                shell, "-NoProfile", "-NonInteractive", "-File", str(path / "run.ps1"),
                str(path / "input.json"),
            ], capture_output=True, text=True, encoding="utf-8", timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            result = json.loads(process.stdout)
            if not admin:
                self.assertEqual(result.pop("updates"), 0)
                self.assertEqual(result.pop("warnings"), [])
            return result

    def test_updates_existing_admin_install_with_explicit_bundle(self):
        for shell in ("powershell.exe", "pwsh"):
            with self.subTest(shell=shell):
                result = self.run_hook(None, r"C:\My Scoop\apps\mymouse\current", shell=shell, version="0.3.2")
                self.assertEqual(result["warnings"], [])
                self.assertEqual(result["updates"], 1)
                self.assertEqual(result["writes"], 0)

    def test_same_or_newer_admin_version_never_prompts(self):
        current = json.loads((ROOT / "bucket/mymouse.json").read_text())["version"]
        for version in (current, "99.0.0"):
            with self.subTest(version=version):
                result = self.run_hook(None, version=version, running=True)
                self.assertEqual(result["warnings"], [])
                self.assertEqual(result["updates"], 0)

    def test_disabled_or_custom_admin_startup_is_preserved(self):
        for settings in ({"disabled": True}, {"custom": True}):
            with self.subTest(settings=settings):
                result = self.run_hook("custom", version="0.3.2", **settings)
                self.assertEqual(result["updates"], 0)
                self.assertEqual(result["writes"], 0)

    def test_busy_cancelled_or_stale_update_explains_how_to_retry(self):
        for settings in ({"running": True}, {"exitCode": 1}, {"stale": True}):
            with self.subTest(settings=settings):
                result = self.run_hook(None, version="0.3.2", **settings)
                self.assertEqual(result["updates"], 0 if settings.get("running") else 1)
                self.assertIn("scoop update --force mymouse", " ".join(result["warnings"]))

    def test_upgrade_repairs_old_version_without_opening_desktop(self):
        value = r'"D:\Scoop\apps\mymouse\0.1.0\mymouse.exe" --data-dir "C:\My Profile\config" daemon run'
        result = self.run_hook(value)
        self.assertEqual(result["value"], r'"D:\Scoop\apps\mymouse\current\mymouse.exe" --background --data-dir "C:\My Profile\config" daemon start')
        self.assertEqual(result["writes"], 1)
        old_start = value.replace("daemon run", "daemon start")
        self.assertEqual(self.run_hook(old_start)["value"], result["value"])
        repeated = self.run_hook(result["value"])
        self.assertEqual(repeated["value"], result["value"])
        self.assertEqual(self.run_hook(value, r"D:\Scoop\apps\mymouse\current")["value"], result["value"])

    def test_disabled_startup_stays_disabled(self):
        result = self.run_hook(None)
        self.assertIsNone(result["value"])
        self.assertEqual(result["writes"], 0)

    def test_other_installation_and_custom_commands_are_preserved(self):
        for value in [
            r'"E:\Other\mymouse\0.1.0\mymouse.exe" --data-dir "C:\profile" daemon run',
            r'"D:\Scoop\apps\mymouse\0.1.0\mymouse.exe" --custom-option',
        ]:
            with self.subTest(value=value):
                self.assertEqual(self.run_hook(value), {"value": value, "writes": 0})

    def test_existing_background_flag_is_not_duplicated(self):
        value = r'"D:\Scoop\apps\mymouse\0.1.1\mymouse.exe" --background --data-dir "C:\profile" daemon run'
        result = self.run_hook(value)
        self.assertEqual(result["value"].count("--background"), 1)
        self.assertIn(r'\current\mymouse.exe"', result["value"])
