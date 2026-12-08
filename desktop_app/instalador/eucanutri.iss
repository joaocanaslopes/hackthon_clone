; EucaNutri — Windows installer (Inno Setup 6).
; Build the app first (pyinstaller --distpath dist_onnx ...) and put config.json in dist_onnx\EucaNutri, then:
;     "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" instalador\eucanutri.iss
; Output: instalador\saida\EucaNutri_Setup.exe

#define Versao "0.6.0"

[Setup]
AppId={{6F1B2C3D-8E4A-4D2B-9C7E-EC0A5B1D2E3F}
AppName=EucaNutri
AppVersion={#Versao}
AppVerName=EucaNutri {#Versao}
AppPublisher=EucaNutri Diagnostics · Green Data Science Hackathon 2026
DefaultDirName={localappdata}\Programs\EucaNutri
DisableDirPage=yes
DisableProgramGroupPage=yes
; Per-user install: no administrator rights needed.
PrivilegesRequired=lowest
OutputDir=saida
OutputBaseFilename=EucaNutri_Setup
SetupIconFile=..\eucanutri_app\ui\icone.ico
UninstallDisplayIcon={app}\EucaNutri.exe
UninstallDisplayName=EucaNutri
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; Updating: a newer setup replaces the old files; the user's data in %LOCALAPPDATA%\EucaNutri is kept.
CloseApplications=yes

[Languages]
Name: "portugues"; MessagesFile: "compiler:Languages\Portuguese.isl"

[Tasks]
Name: "ambientetrabalho"; Description: "Criar um ícone no ambiente de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "..\dist_onnx\EucaNutri\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\EucaNutri"; Filename: "{app}\EucaNutri.exe"; AppUserModelID: "RAIZ.EucaNutri"
Name: "{autodesktop}\EucaNutri"; Filename: "{app}\EucaNutri.exe"; AppUserModelID: "RAIZ.EucaNutri"; Tasks: ambientetrabalho

[Run]
Filename: "{app}\EucaNutri.exe"; Description: "Abrir o EucaNutri"; Flags: nowait postinstall skipifsilent
