#define AppVersion GetEnv("CHELSEA_VERSION")
#if AppVersion == ""
  #define AppVersion "0.2.0"
#endif
#define BuildDir "..\.."

[Setup]
AppId={{3F6A1C52-8E4B-4D1A-9B7E-6C2D5A8F4E19}
AppName=Chelsea
AppVersion={#AppVersion}
AppPublisher=Riyan Parvez
AppPublisherURL=https://github.com/riyaniii/Chelsea
DefaultDirName={autopf}\Chelsea
DefaultGroupName=Chelsea
DisableProgramGroupPage=yes
LicenseFile=..\..\COPYING
OutputDir={#BuildDir}\installer
OutputBaseFilename=Chelsea-{#AppVersion}-Setup
SetupIconFile={#BuildDir}\build\chelsea.ico
UninstallDisplayIcon={app}\Chelsea.exe
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
WizardStyle=modern
CloseApplications=force

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#BuildDir}\dist\Chelsea\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Chelsea"; Filename: "{app}\Chelsea.exe"
Name: "{autodesktop}\Chelsea"; Filename: "{app}\Chelsea.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Chelsea.exe"; Description: "{cm:LaunchProgram,Chelsea}"; Flags: nowait postinstall skipifsilent
