#ifndef ProgramBuild
  #define ProgramBuild "dist\ArchiwumKsiazek"
#endif

[Setup]
AppId={{BF79E157-5797-4B95-BF67-BC57D96477A3}
AppName=Archiwum Książek
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\ArchiwumKsiazek
DefaultGroupName=Archiwum Książek
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
MinVersion=10.0
UninstallDisplayName=Archiwum Książek
UninstallDisplayIcon={app}\ArchiwumKsiazek.exe
SetupIconFile=archiwum.ico
OutputDir=.
OutputBaseFilename=ArchiwumKsiazek-Instalator
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
VersionInfoVersion=1.0.0.0
VersionInfoProductName=Archiwum Książek
VersionInfoDescription=Instalator Archiwum Książek

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"

[Tasks]
Name: "desktopicon"; Description: "Utwórz skrót na pulpicie"; GroupDescription: "Skróty"; Flags: unchecked

[Files]
Source: "{#ProgramBuild}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Archiwum Książek"; Filename: "{app}\ArchiwumKsiazek.exe"
Name: "{autodesktop}\Archiwum Książek"; Filename: "{app}\ArchiwumKsiazek.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ArchiwumKsiazek.exe"; Description: "Uruchom Archiwum Książek"; Flags: nowait postinstall skipifsilent
