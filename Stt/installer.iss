; Inno Setup Script for UniqGuru STT
; Creates Windows installer with Whisper model bundled

[Setup]
AppName=UniqGuru AI ToolBox - Voice-to-Text
AppVersion=1.0.0
AppVerName=UniqGuru STT v1.0.0
AppPublisher=UniqGuru
AppPublisherURL=https://www.uniqguru.com
AppSupportURL=https://www.uniqguru.com/support
AppUpdatesURL=https://www.uniqguru.com/updates
DefaultDirName={autopf}\UniqGuru\VoiceToText
DefaultGroupName=UniqGuru
AllowNoIcons=yes
LicenseFile=LICENSE
InfoBeforeFile=README.md
OutputDir=dist\installer
OutputBaseFilename=UniqGuru_STT_Setup_v1.0.0
SetupIconFile=assets\icon.ico
Compression=lzma2/max
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
MinVersion=10.0
WizardStyle=modern
UninstallDisplayIcon={app}\UniqGuruSTT.exe
UninstallDisplayName=UniqGuru Voice-to-Text
PrivilegesRequired=admin
DisableProgramGroupPage=no
DisableReadyPage=no
DisableStartupPrompt=no
DisableWelcomePage=no

; Code signing (requires certificate)
; SignTool=signtool
; SignedUninstaller=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
; Main application files
Source: "dist\UniqGuruSTT\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; Whisper model files (3GB) - Comment out for on-demand version
Source: "models\whisper-large-v3\*"; DestDir: "{app}\models\whisper-large-v3"; Flags: ignoreversion recursesubdirs createallsubdirs

; Configuration files
Source: ".env.example"; DestDir: "{app}"; Flags: ignoreversion

; Documentation
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "WHISPER_OFFLINE_GUIDE.md"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "SAMPLE_AUDIO_GUIDE.md"; DestDir: "{app}\docs"; Flags: ignoreversion

; Sample audio files (if available)
; Source: "samples\*"; DestDir: "{app}\samples"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\UniqGuru Voice-to-Text"; Filename: "{app}\UniqGuruSTT.exe"
Name: "{group}\Documentation"; Filename: "{app}\README.md"
Name: "{group}\{cm:UninstallProgram,UniqGuru STT}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\UniqGuru STT"; Filename: "{app}\UniqGuruSTT.exe"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\UniqGuru STT"; Filename: "{app}\UniqGuruSTT.exe"; Tasks: quicklaunchicon

[Run]
; Launch app after installation
Filename: "{app}\UniqGuruSTT.exe"; Description: "{cm:LaunchProgram,UniqGuru Voice-to-Text}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Clean up user data on uninstall (optional)
Type: filesandordirs; Name: "{userappdata}\UniqGuru\VoiceToText"

[Code]
// Custom installation code

var
  ModelDownloadPage: TOutputProgressWizardPage;

procedure InitializeWizard;
begin
  // Create custom page for model download progress (if implementing on-demand)
  ModelDownloadPage := CreateOutputProgressPage('Downloading AI Model',
    'Please wait while the Whisper large-v3 model is downloaded...');
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  // Check for sufficient disk space (6GB required)
  if GetSpaceOnDisk(ExpandConstant('{app}'), True, True) < Int64(6442450944) then
  begin
    Result := 'Insufficient disk space. At least 6GB required for installation.';
    Exit;
  end;

  Result := '';
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    // Post-installation tasks
    // Could trigger model download here for on-demand version
  end;
end;

function InitializeUninstall(): Boolean;
begin
  Result := MsgBox('This will remove UniqGuru Voice-to-Text and all associated files. Continue?',
    mbConfirmation, MB_YESNO) = IDYES;
end;

[Messages]
BeveledLabel=UniqGuru AI ToolBox
SetupWindowTitle=Setup - UniqGuru Voice-to-Text
WelcomeLabel1=Welcome to UniqGuru Voice-to-Text Setup
WelcomeLabel2=This will install UniqGuru Voice-to-Text with the Whisper large-v3 AI model for offline speech recognition.%n%nFeatures:%n• Offline transcription (complete privacy)%n• Multiple languages (English, Chinese, Malay)%n• Enterprise-grade accuracy%n• File upload and live recording%n%nNote: This installation requires approximately 6GB of disk space.