; Inno Setup Script for CSV Column Matching Tool

#define MyAppName "CSV Column Matching Tool"
#define MyAppVersion "1.0"
#define MyAppPublisher "Amit Kumar"
#define MyAppURL "https://github.com/your-repo/ai_csv_column_matching_tool"
#define MyAppExeName "CSV_Column_Matcher.exe"

[Setup]
AppId={{12345678-1234-1234-1234-123456789012}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
; LicenseFile=LICENSE
OutputDir=.
OutputBaseFilename=CSV_Column_Matcher_Installer
; SetupIconFile=icon.ico  ; Commented out since we don't have an icon file
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\CSV_Column_Matcher.exe"; DestDir: "{app}"; Flags: ignoreversion
; Include sample CSV files if available
; Source: "government_projects.csv"; DestDir: "{app}"; Flags: ignoreversion
; Source: "commercial_engagements.csv"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:ProgramOnTheWeb,{#MyAppName}}"; Filename: "{#MyAppURL}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{commondesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent