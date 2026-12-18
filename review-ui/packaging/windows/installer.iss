; Instalador de «Revisar propuestas» para Windows (Inno Setup 6).
; Lo compila packaging/build.py en GitHub Actions. El usuario final solo hace doble clic.
; Instala para el usuario actual, sin permisos de administrador, y crea el acceso directo
; «Revisar propuestas» en el escritorio y en el menú Inicio. No toca los datos de Bridge Projects.

#ifndef AppVersion
  #define AppVersion "0.1.0"
#endif
#ifndef SourceDir
  #error "Definí SourceDir (carpeta dist\RevisarPropuestas)"
#endif
#ifndef OutputDir
  #define OutputDir "."
#endif
#ifndef IconFile
  #define IconFile "..\..\assets\icon.ico"
#endif
#define AppName "Revisar propuestas"
#define AppExe "RevisarPropuestas.exe"

[Setup]
AppId={{6F1D3B2A-8C4E-4B7A-9E21-3A5C7D9B1E42}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=César Riat
AppPublisherURL=https://github.com/cesarriat/dot-artifact-bridge
AppSupportURL=https://github.com/cesarriat/dot-artifact-bridge/issues
DefaultDirName={autopf}\Revisar propuestas
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
OutputDir={#OutputDir}
OutputBaseFilename=RevisarPropuestas-{#AppVersion}-Windows
SetupIconFile={#IconFile}
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
ShowLanguageDialog=auto

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

; Los proyectos y las propuestas quedan en %LOCALAPPDATA%\DotArtifactBridge y no se borran al desinstalar.
