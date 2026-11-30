; Inno Setup script for the Windows 11 version of TinyNotes.
; Build from the repository root:
;   ISCC.exe /DMyAppVersion=4.2.0 packaging\windows.iss

#ifndef MyAppVersion
#define MyAppVersion "4.2.0"
#endif

[Setup]
AppId={{6E9A3A5C-7B1D-4C7E-9D3A-0F6B2C8E4A11}
AppName=TinyNotes
AppVersion={#MyAppVersion}
AppVerName=TinyNotes {#MyAppVersion}
AppPublisher=netcx604
AppPublisherURL=https://github.com/netcx604/tinynotes
AppSupportURL=https://github.com/netcx604/tinynotes/issues
AppUpdatesURL=https://github.com/netcx604/tinynotes/releases
DefaultDirName={autopf}\TinyNotes
DefaultGroupName=TinyNotes
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=TinyNotes-{#MyAppVersion}-Windows-x64-Setup
SetupIconFile=..\tinynotes\assets\icon.ico
UninstallDisplayIcon={app}\TinyNotes.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
CloseApplications=yes
RestartApplications=no
VersionInfoVersion={#MyAppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\TinyNotes\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "installed.flag"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\TinyNotes"; Filename: "{app}\TinyNotes.exe"
Name: "{group}\{cm:UninstallProgram,TinyNotes}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\TinyNotes"; Filename: "{app}\TinyNotes.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\TinyNotes.exe"; Description: "{cm:LaunchProgram,TinyNotes}"; Flags: nowait postinstall skipifsilent
