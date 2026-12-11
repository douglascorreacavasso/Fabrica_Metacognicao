#define AppName "Fábrica de Metacognição"
#define AppVersion "31.2.0"
[Setup]
AppId={{EB7B7F66-DBD4-4938-B9ED-0A2CA577F71D}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Douglas Corrêa Cavasso
DefaultDirName={localappdata}\Programs\MMC
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=MMC-Setup-x64
SetupIconFile=..\assets\mmc.ico
UninstallDisplayIcon={app}\MMC.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
[Files]
Source: "..\dist\MMC\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\MMC.exe"; WorkingDir: "{app}"; IconFilename: "{app}\MMC.exe"; AppUserModelID: "Douglas.Cavasso.MMC.Desktop"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\MMC.exe"; Tasks: desktopicon; WorkingDir: "{app}"; IconFilename: "{app}\MMC.exe"; AppUserModelID: "Douglas.Cavasso.MMC.Desktop"
[Run]
Filename: "{app}\MMC.exe"; Description: "Abrir a Fábrica de Metacognição"; Flags: nowait postinstall skipifsilent
