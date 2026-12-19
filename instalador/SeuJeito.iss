; Seu Jeito (Painel de Vídeos) — instalador de um clique (Inno Setup 6)
; Instala só para o usuário atual, sem pedir senha de administrador.
; Programa: %LOCALAPPDATA%\Programs\SeuJeito
; Dados da pessoa: %LOCALAPPDATA%\SeuJeito  (o desinstalador NÃO apaga)

#define Nome "Seu Jeito"
#define Versao "1.0.0"
#define Pacote "A:\SeuJeito-build\pacote"

[Setup]
AppId={{8926023C-A3D3-5652-88C5-2253D0D19D89}
AppName={#Nome}
AppVersion={#Versao}
AppPublisher=Seu Jeito — Painel de Vídeos (código aberto)
AppPublisherURL=
DefaultDirName={localappdata}\Programs\SeuJeito
DefaultGroupName=Seu Jeito
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=A:\SeuJeito-build
OutputBaseFilename=Seu-Jeito-Instalador
SetupIconFile={#Pacote}\SeuJeito.ico
UninstallDisplayIcon={app}\SeuJeito.ico
UninstallDisplayName=Seu Jeito — Painel de Vídeos
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
InfoAfterFile={#Pacote}\LEIA-ME.txt
; Sem assinatura digital por enquanto: o Windows pode mostrar o aviso
; do SmartScreen ("Windows protegeu seu PC" -> Mais informações ->
; Executar assim mesmo). Documentado no LEIA-ME e no README.

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "{#Pacote}\SeuJeito.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Pacote}\SeuJeito.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Pacote}\LEIA-ME.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Pacote}\AVISO-WINDOWS.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Pacote}\app\*"; DestDir: "{app}\app"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Pacote}\python\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Pacote}\ferramentas\*"; DestDir: "{app}\ferramentas"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Pacote}\LICENCAS\*"; DestDir: "{app}\LICENCAS"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Seu Jeito"; Filename: "{app}\SeuJeito.exe"; IconFilename: "{app}\SeuJeito.ico"; Comment: "Seu Jeito — Painel de Vídeos"
Name: "{group}\Aviso do Windows (se travar)"; Filename: "{app}\AVISO-WINDOWS.txt"; Comment: "Passo a passo do aviso azul do Windows (SmartScreen)"
Name: "{group}\Desinstalar o Seu Jeito"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Seu Jeito"; Filename: "{app}\SeuJeito.exe"; IconFilename: "{app}\SeuJeito.ico"; Tasks: desktopicon; Comment: "Seu Jeito — Painel de Vídeos"

[Run]
Filename: "{app}\SeuJeito.exe"; Description: "Abrir o Seu Jeito agora"; Flags: nowait postinstall skipifsilent

; Desinstalar remove só o programa (inclusive __pycache__ gerado no uso).
; Projetos, fotos, clipes, músicas e a chave da pessoa ficam em
; %LOCALAPPDATA%\SeuJeito, fora daqui, e sobrevivem à desinstalação.
[UninstallDelete]
Type: filesandordirs; Name: "{app}\app"
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\ferramentas"
Type: filesandordirs; Name: "{app}\LICENCAS"
