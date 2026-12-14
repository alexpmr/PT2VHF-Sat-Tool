#define AppName "PT2VHF Sat Tool"
#define AppVersion "1.10.2"
; v1.7.2: o executavel instalado leva a versao no nome (PT2VHF-Sat-Tool-v1.7.2.exe)
#define AppExe "PT2VHF-Sat-Tool-v" + AppVersion + ".exe"
#ifndef BuildFlavor
  #define BuildFlavor "Win11-x64"
#endif
#ifndef MinTarget
  #define MinTarget "10.0.17763"
#endif
#ifndef TargetArch
  #define TargetArch "x64compatible"
#endif
[Setup]
; v1.9.9: só Windows 10/11 x64 (a edição Windows 7, com AppId 733AA8A2-..., foi aposentada).
AppId={{833AA8A2-ABBD-41FA-8D26-BDE04044D23B}
#if BuildFlavor == "Win11-x64"
AppName={#AppName} (Windows 10/11 x64)
#else
AppName={#AppName} ({#BuildFlavor})
#endif
AppVersion={#AppVersion}
AppPublisher=PT2VHF
AppPublisherURL=https://www.pt2vhf.com/sat
; SignPath Foundation: nome do produto e versão nos metadados do Setup.exe (iguais aos do EXE do PyInstaller)
VersionInfoProductName={#AppName}
VersionInfoProductVersion={#AppVersion}
VersionInfoProductTextVersion={#AppVersion}
VersionInfoVersion={#AppVersion}
VersionInfoTextVersion={#AppVersion}
VersionInfoCompany=PT2VHF
VersionInfoDescription={#AppName} Setup
DefaultDirName={localappdata}\Programs\PT2VHF Sat Tool {#BuildFlavor}
DefaultGroupName=PT2VHF Sat Tool {#BuildFlavor}
OutputDir=..\dist
OutputBaseFilename=PT2VHF-Sat-Tool-v{#AppVersion}-{#BuildFlavor}-Setup
SetupIconFile=..\assets\branding\app-icon.ico
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed={#TargetArch}
#if BuildFlavor == "Win11-x64"
ArchitecturesInstallIn64BitMode=x64compatible
#endif
MinVersion={#MinTarget}
PrivilegesRequired=lowest
WizardStyle=modern
; v1.10.0 (SignPath, "Respect user privacy"): política de privacidade mostrada antes de instalar
InfoBeforeFile=privacidade.txt
UninstallDisplayIcon={app}\{#AppExe}
CloseApplications=yes
CloseApplicationsFilter=*.exe,*.dll,*.pak,*.dat,*.bin
RestartApplications=no
AppMutex=PT2VHF_Sat_Tool_Running
[UninstallDelete]
Type: files; Name: "{app}\installer-choices.json"
[InstallDelete]
; executaveis de versoes anteriores (nome fixo antigo e nomes com versao)
Type: files; Name: "{app}\PT2VHF-Sat-Tool.exe"
Type: files; Name: "{app}\PT2VHF-Sat-Tool-v*.exe"
[Files]
Source: "..\dist\PT2VHF-Sat-Tool\*"; Excludes: "\PT2VHF-Sat-Tool.exe"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\dist\PT2VHF-Sat-Tool\PT2VHF-Sat-Tool.exe"; DestDir: "{app}"; DestName: "{#AppExe}"; Flags: ignoreversion
[Icons]
Name: "{group}\PT2VHF Sat Tool"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\PT2VHF Sat Tool {#BuildFlavor}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos adicionais:"
; v1.10.0: o indicativo vai para a lista de usuários de www.pt2vhf.com/sat; desmarcar grava share_callsign=false
Name: "sharecallsign"; Description: "Informar meu indicativo à lista de usuários em www.pt2vhf.com/sat (Share my callsign; muda depois em Configurações > Geral)"; GroupDescription: "Privacidade:"
; v1.10.0 (SignPath, "Announce system changes"): o wdi-simple --stealth-cert põe um certificado autoassinado nos repositórios confiáveis
Name: "rtlsdr"; Description: "Preparar RTL-SDR: instala o driver WinUSB só na interface 0 do dongle e, para isso, um certificado autoassinado (criado só para este driver) nos certificados confiáveis do Windows"; GroupDescription: "Receptor SDR:"
[Run]
Filename: "{app}\_internal\drivers\wdi-simple.exe"; Parameters: "-n ""RTL2832U (PT2VHF Sat Tool)"" -m Realtek -v 0x0BDA -p 0x2838 -i 0 -t 0 -f rtlsdr_2838_pt2vhf.inf -d ""{tmp}\rtlsdr"" --stealth-cert -s -o 60000"; StatusMsg: "Preparando driver do RTL-SDR (WinUSB)..."; Flags: runhidden waituntilterminated skipifdoesntexist; Tasks: rtlsdr; Check: not WizardSilent and not IsOta
Filename: "{app}\_internal\drivers\wdi-simple.exe"; Parameters: "-n ""RTL2832U (PT2VHF Sat Tool)"" -m Realtek -v 0x0BDA -p 0x2832 -i 0 -t 0 -f rtlsdr_2832_pt2vhf.inf -d ""{tmp}\rtlsdr"" --stealth-cert -s -o 60000"; Flags: runhidden waituntilterminated skipifdoesntexist; Tasks: rtlsdr; Check: not WizardSilent and not IsOta
Filename: "{app}\{#AppExe}"; Description: "Executar PT2VHF Sat Tool"; Flags: nowait postinstall skipifsilent
; OTA: o atualizador antigo reabria o caminho do EXE anterior, que agora muda a cada versao; o Setup abre o novo.
Filename: "{app}\{#AppExe}"; Flags: nowait runasoriginaluser; Check: IsOta
[Code]
// v1.7.1: atualizacao automatica (OTA) passa /OTA; a etapa do driver RTL-SDR nunca roda nela.
function IsOta(): Boolean;
var
  I: Integer;
begin
  Result := False;
  for I := 1 to ParamCount do
    if CompareText(ParamStr(I), '/OTA') = 0 then
      Result := True;
end;

// v1.10.2 (relato do operador, 14/12/2026: OTA 1.9.8 -> 1.9.9 com codigo 1, "Got EAbort exception"):
// com duas ou mais copias abertas (antes da v1.9.9 nao havia instancia unica), cada copia baixava e abria o
// seu atualizador, que espera so o proprio PID. A copia que sobrava segurava o AppMutex; em /SILENT
// /SUPPRESSMSGBOXES o Inno responde Cancelar ao "programa em execucao" e aborta. Como o InitializeSetup roda
// ANTES da checagem do AppMutex, no OTA o Setup (1) instala um de cada vez (o segundo espera o primeiro) e
// (2) fecha as copias que ainda estiverem abertas. Vale tambem para o atualizador das versoes antigas, que nao muda.
const
  AppMutexName = 'PT2VHF_Sat_Tool_Running';
  OtaSetupMutexName = 'PT2VHF_Sat_Tool_OTA_Setup';
  ERROR_ALREADY_EXISTS = 183;

var
  OtaSetupMutex: THandle;

function CreateMutex(lpMutexAttributes: Cardinal; bInitialOwner: Cardinal; lpName: String): THandle;
  external 'CreateMutexW@kernel32.dll stdcall';
function CloseHandle(hObject: THandle): Cardinal;
  external 'CloseHandle@kernel32.dll stdcall';

function WaitAppClosed(Seconds: Integer): Boolean;
var
  I: Integer;
begin
  for I := 1 to Seconds * 2 do
  begin
    if not CheckForMutexes(AppMutexName) then
    begin
      Result := True;
      Exit;
    end;
    Sleep(500);
  end;
  Result := not CheckForMutexes(AppMutexName);
end;

// Somente processos do Sat Tool (PT2VHF-Sat-Tool*.exe), nunca o proprio Setup nem outros programas PT2VHF.
procedure CloseOtherCopies(Force: Boolean);
var
  Action: String;
  Code: Integer;
begin
  if Force then
    Action := 'Stop-Process -Id $_.Id -Force'
  else
    Action := '[void]$_.CloseMainWindow()';
  Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    '-NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "Get-Process | Where-Object { ' +
    '$_.ProcessName -like ''PT2VHF-Sat-Tool*'' -and $_.ProcessName -notlike ''*Setup*'' } | ' +
    'ForEach-Object { ' + Action + ' }"',
    '', SW_HIDE, ewWaitUntilTerminated, Code);
end;

function InitializeSetup(): Boolean;
var
  I: Integer;
begin
  Result := True;
  if not IsOta then
    Exit;
  OtaSetupMutex := CreateMutex(0, 1, OtaSetupMutexName);
  if (OtaSetupMutex <> 0) and (DLLGetLastError = ERROR_ALREADY_EXISTS) then
  begin
    // Outra copia antiga abriu o seu atualizador ao mesmo tempo: espera o primeiro Setup terminar (o mutex
    // some quando o processo dele sai) e so entao segue. Instalar em paralelo misturaria os arquivos.
    // (O CI mostrou que sair aqui com codigo 0 nao funciona: o Setup.exe devolvia 1. Por isso este segue e reinstala.)
    Log('OTA: outro instalador do OTA ja esta rodando; esperando ele terminar');
    CloseHandle(OtaSetupMutex);
    I := 0;
    while CheckForMutexes(OtaSetupMutexName) and (I < 1800) do
    begin
      Sleep(1000);
      I := I + 1;
    end;
    Log('OTA: o outro instalador terminou; seguindo');
    OtaSetupMutex := CreateMutex(0, 1, OtaSetupMutexName);
  end;
  if not WaitAppClosed(15) then
  begin
    Log('OTA: ainda ha copias do programa abertas; pedindo para fecharem');
    CloseOtherCopies(False);
    if not WaitAppClosed(20) then
    begin
      Log('OTA: encerrando as copias que nao fecharam');
      CloseOtherCopies(True);
      WaitAppClosed(10);
    end;
  end;
end;

// v1.10.0: grava a escolha de privacidade ao lado do EXE; o programa aplica uma vez por instalação (config.py).
// O OTA não grava, para não desfazer o que o operador mudou depois em Configurações.
procedure CurStepChanged(CurStep: TSetupStep);
var
  Share: String;
begin
  if (CurStep = ssPostInstall) and not IsOta then
  begin
    if WizardIsTaskSelected('sharecallsign') then
      Share := 'true'
    else
      Share := 'false';
    SaveStringToFile(ExpandConstant('{app}\installer-choices.json'),
      '{"id": "' + GetDateTimeString('yyyymmddhhnnss', #0, #0) + '", "share_callsign": ' + Share + '}', False);
  end;
end;
