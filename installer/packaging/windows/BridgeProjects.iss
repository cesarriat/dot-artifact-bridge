; Instalador único de Bridge Projects para Windows (Inno Setup 6).
; Lo compila packaging/build.py en GitHub Actions. El usuario final hace doble clic y nada más.
; - Instala para el usuario actual, sin permisos de administrador y sin Python.
; - Trae el servidor MCP, la guía (Skill) y Revisar propuestas.
; - Al terminar abre «Bridge Projects», que detecta las apps de IA y conecta solo las que elijas.
; - Actualizar: volver a ejecutar un instalador más nuevo. Conserva proyectos, datos y conexiones.
; - Desinstalar: quita solo las conexiones y guías que creó este instalador. Los proyectos quedan.

#ifndef AppVersion
  #define AppVersion "0.1.0"
#endif
#ifndef SourceDir
  #error "Definí SourceDir (carpeta dist\BridgeProjects)"
#endif
#ifndef OutputDir
  #define OutputDir "."
#endif
#ifndef IconFile
  #define IconFile "..\..\..\review-ui\assets\icon.ico"
#endif
#define AppName "Bridge Projects"
#define CenterExe "BridgeProjects.exe"
#define ReviewExe "RevisarPropuestas.exe"
#define StandaloneReviewKey "Software\Microsoft\Windows\CurrentVersion\Uninstall\{6F1D3B2A-8C4E-4B7A-9E21-3A5C7D9B1E42}_is1"

[Setup]
AppId={{B5D3C8E1-6A2F-4F0B-9C7D-2E4A1F8B3C90}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=César Riat
AppPublisherURL=https://github.com/cesarriat/dot-artifact-bridge
AppSupportURL=https://github.com/cesarriat/dot-artifact-bridge/issues
DefaultDirName={autopf}\Bridge Projects
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
OutputDir={#OutputDir}
OutputBaseFilename=BridgeProjects-{#AppVersion}-Windows
SetupIconFile={#IconFile}
UninstallDisplayIcon={app}\{#CenterExe}
UninstallDisplayName={#AppName}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
RestartApplications=no
ShowLanguageDialog=auto

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
es.OpenCenter=Abrir Bridge Projects para conectar tus apps de IA
en.OpenCenter=Open Bridge Projects to connect your AI apps

[InstallDelete]
; Al actualizar, se reemplaza el programa completo. Los datos están en %LOCALAPPDATA%\DotArtifactBridge.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#CenterExe}"; WorkingDir: "{app}"
Name: "{autoprograms}\Revisar propuestas"; Filename: "{app}\{#ReviewExe}"; WorkingDir: "{app}"; Check: not StandaloneReview
Name: "{autodesktop}\Revisar propuestas"; Filename: "{app}\{#ReviewExe}"; WorkingDir: "{app}"; Check: not StandaloneReview

[Run]
Filename: "{app}\{#CenterExe}"; Parameters: "--after-install"; Description: "{cm:OpenCenter}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{app}\{#CenterExe}"; Parameters: "--uninstall-cleanup"; Flags: runhidden waituntilterminated; RunOnceId: "BridgeProjectsCleanup"

[Code]
{ Si ya está instalada la versión independiente de Revisar propuestas, se conservan sus accesos directos. }
function StandaloneReview: Boolean;
begin
  Result := RegKeyExists(HKCU, '{#StandaloneReviewKey}');
end;
