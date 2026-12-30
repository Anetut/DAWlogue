; Inno Setup script for the Windows installer, ReDAWnance-<version>-Setup.exe.
; Build it with `python -m tools.build_app`, which passes the defines below; only the person
; building needs Inno Setup, people installing ReDAWnance just run the setup file.

#ifndef AppVersion
  #error Build with `python -m tools.build_app`, which passes AppVersion and the other defines
#endif

[Setup]
; Never change AppId: Windows uses it to recognise updates and to uninstall.
AppId={{19D8C73C-D946-44B9-8D9B-B4A14DFEB889}
AppName=ReDAWnance
AppVersion={#AppVersion}
AppVerName=ReDAWnance {#AppVersion}
AppPublisher=Aneta Șuța-Noje
AppCopyright=© 2026 Aneta Șuța-Noje
; Installs for the current user without asking for administrator rights; people with those rights
; may choose "all users" instead.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DefaultDirName={autopf}\ReDAWnance
DisableProgramGroupPage=yes
LicenseFile={#RepositoryRoot}\EULA.md
OutputDir={#RepositoryRoot}\dist
OutputBaseFilename=ReDAWnance-{#AppVersion}-Setup
SetupIconFile={#RepositoryRoot}\redawnance\desktop\icons\redawnance.ico
UninstallDisplayIcon={app}\ReDAWnance.exe
UninstallDisplayName=ReDAWnance
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
#ifdef SignCommand
SignTool=redawnance
SignedUninstaller=yes
#endif

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "{#AppFolder}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "{#WebView2Installer}"; DestDir: "{tmp}"; Flags: deleteafterinstall; Check: NeedsWebView2

[Icons]
; The same app id the app gives its window (redawnance/desktop/window_icon.py): through it Windows
; finds the name "ReDAWnance" for the tray's notices and its settings, and a pinned shortcut and the
; running window share one taskbar button.
Name: "{autoprograms}\ReDAWnance"; Filename: "{app}\ReDAWnance.exe"; AppUserModelID: "ReDAWnance.App"
Name: "{autodesktop}\ReDAWnance"; Filename: "{app}\ReDAWnance.exe"; Tasks: desktopicon; \
  AppUserModelID: "ReDAWnance.App"

[Run]
; The app's window needs Microsoft Edge WebView2. Windows 11 always has it; some Windows 10
; machines do not, and then Microsoft's own installer (downloaded while installing) adds it.
Filename: "{tmp}\MicrosoftEdgeWebview2Setup.exe"; Parameters: "/silent /install"; \
  StatusMsg: "Installing Microsoft Edge WebView2 (needs an internet connection)…"; \
  Check: NeedsWebView2; Flags: waituntilterminated
Filename: "{app}\ReDAWnance.exe"; Description: "Start ReDAWnance"; Flags: nowait postinstall skipifsilent

[Code]
const
  WebView2ClientKey = 'Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';

function HasWebView2In(RootKey: Integer; SubKey: String): Boolean;
var
  Version: String;
begin
  Result := RegQueryStringValue(RootKey, SubKey, 'pv', Version)
    and (Version <> '') and (Version <> '0.0.0.0');
end;

{ Where Microsoft's documentation says to look for an installed WebView2 runtime. }
function NeedsWebView2: Boolean;
begin
  Result := not (HasWebView2In(HKLM, 'SOFTWARE\WOW6432Node\' + WebView2ClientKey)
    or HasWebView2In(HKLM, 'SOFTWARE\' + WebView2ClientKey)
    or HasWebView2In(HKCU, 'Software\' + WebView2ClientKey));
end;

{ After uninstalling, ask whether to remove the app's own settings and logs as well. The projects'
  version history (their hidden .redawnance folders) is the user's work and always stays. A silent
  uninstall, and "No", the default, keep everything. }
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  AppDataFolder: String;
begin
  if (CurUninstallStep <> usPostUninstall) or UninstallSilent then
    Exit;
  AppDataFolder := ExpandConstant('{userappdata}\ReDAWnance');
  if not DirExists(AppDataFolder) then
    Exit;
  if MsgBox('Also remove ReDAWnance''s settings and log files?' + #13#10#13#10 +
      'Your projects and their version history are not affected.',
      mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
    DelTree(AppDataFolder, True, True, True);
end;
