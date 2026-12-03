#define MyAppName "TRAUMA PRO"
#define MyAppVersion "1.0.0"
#define MyAppExeName "TRAUMA_PRO.exe"
[Setup]
AppId={{A7A5D98E-BB54-47B7-9BC9-7EA0A0B1C100}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\TRAUMA PRO
DefaultGroupName=TRAUMA PRO
OutputDir=..\dist
OutputBaseFilename=TRAUMA_PRO_Setup
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
[Files]
Source: "..\dist\TRAUMA_PRO\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\TRAUMA PRO"; Filename: "{app}\TRAUMA_PRO.exe"
[Run]
Filename: "{app}\TRAUMA_PRO.exe"; Description: "Запустить TRAUMA PRO"; Flags: postinstall nowait skipifsilent
[Code]
var
  SpecialtyPage: TInputOptionWizardPage;
procedure InitializeWizard();
begin
  SpecialtyPage := CreateInputOptionPage(wpSelectDir, 'Профиль специалиста',
    'Выберите специальность',
    'Установщик подготовит профиль и соответствующий набор материалов.', True, False);
  SpecialtyPage.Add('Травматолог-ортопед');
  SpecialtyPage.Add('Хирург кисти');
  SpecialtyPage.Add('Ортопед');
  SpecialtyPage.Add('Детский травматолог');
  SpecialtyPage.Add('Нейрохирург');
  SpecialtyPage.Add('Хирург стопы');
  SpecialtyPage.Add('Врач-рентгенолог');
  SpecialtyPage.Add('Общая хирургия');
  SpecialtyPage.SelectedValueIndex := 0;
end;
procedure CurStepChanged(CurStep: TSetupStep);
var
  ProfileId, DataDir, ProfileJson: String;
begin
  if CurStep = ssPostInstall then
  begin
    case SpecialtyPage.SelectedValueIndex of
      1: ProfileId := 'hand';
      2: ProfileId := 'ortho';
      3: ProfileId := 'peds';
      4: ProfileId := 'neuro';
      5: ProfileId := 'foot';
      6: ProfileId := 'radiology';
      7: ProfileId := 'general_surgery';
    else
      ProfileId := 'trauma';
    end;
    DataDir := ExpandConstant('{localappdata}\TRAUMA_PRO');
    ForceDirectories(DataDir);
    ProfileJson := '{"specialty":"' + ProfileId + '","setup_done":true,"favorites":[],"notes":[]}';
    SaveStringToFile(DataDir + '\profile.json', ProfileJson, False);
  end;
end;
