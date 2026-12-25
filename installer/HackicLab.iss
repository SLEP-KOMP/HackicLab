; Установщик HackicLab (Inno Setup 6).
; Собирается tools/build_release.py --variant installer:
;   ISCC.exe /DMyAppVersion=<версия> installer\HackicLab.iss
; Исходники для установки — уже собранная onedir-папка dist\HackicLab_<версия>_windows_x64.

#ifndef MyAppVersion
  #define MyAppVersion "0.0.0.0"
#endif

#define ProjectRoot AddBackslash(SourcePath) + "..\"
#define SourceDir ProjectRoot + "dist\HackicLab_" + MyAppVersion + "_windows_x64"
#define IconFile ProjectRoot + "hackiclab\assets\branding\icon.ico"

[Setup]
AppId={{B3E7C2A1-9D4F-4E8B-A6C5-1F2D3E4A5B6C}
AppName=HackicLab
AppVersion={#MyAppVersion}
AppVerName=HackicLab {#MyAppVersion}
AppPublisher=HackicLab
AppPublisherURL=https://github.com/slep-komp-labs/HackicLab
AppSupportURL=https://github.com/slep-komp-labs/HackicLab
AppUpdatesURL=https://github.com/slep-komp-labs/HackicLab/releases
DefaultDirName={autopf}\HackicLab
DisableDirPage=auto
DefaultGroupName=HackicLab
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir={#ProjectRoot}dist
OutputBaseFilename=HackicLab_{#MyAppVersion}_windows_x64_setup
SetupIconFile={#IconFile}
UninstallDisplayIcon={app}\HackicLab_{#MyAppVersion}_windows_x64.exe
UninstallDisplayName=HackicLab
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
RestartApplications=no
LanguageDetectionMethod=uilanguage
ShowLanguageDialog=yes

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
; Старый EXE с другим версионным именем после обновления не должен оставаться.
Type: files; Name: "{app}\HackicLab_*_windows_x64.exe"

[Icons]
Name: "{autoprograms}\HackicLab"; Filename: "{app}\HackicLab_{#MyAppVersion}_windows_x64.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\HackicLab"; Filename: "{app}\HackicLab_{#MyAppVersion}_windows_x64.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Registry]
; Маркер установленной копии: приложение отличает установку от портативного ZIP.
Root: HKLM; Subkey: "Software\HackicLab"; ValueType: string; ValueName: "InstallDir"; ValueData: "{app}"; Flags: uninsdeletekey

[Run]
Filename: "{app}\HackicLab_{#MyAppVersion}_windows_x64.exe"; Description: "{cm:LaunchProgram,HackicLab}"; Flags: nowait postinstall skipifsilent shellexec

[UninstallDelete]
; Удаляем все пользовательские данные HackicLab, чтобы после удаления не оставалось следов.
Type: filesandordirs; Name: "{%USERPROFILE}\.hackiclab"
Type: filesandordirs; Name: "{localappdata}\HackicLab"
Type: filesandordirs; Name: "{userappdata}\HackicLab"
