; DRAFT, NOT TESTED. Inno Setup script: wraps the PyInstaller folder dist\Vocalis into Vocalis-Setup.exe
; Steps: python build_exe.py   ->   open this file in Inno Setup -> Build
[Setup]
AppName=Vocalis
AppVersion=1.3.0
DefaultDirName={autopf}\Vocalis
DefaultGroupName=Vocalis
OutputDir=Output
OutputBaseFilename=Vocalis-Setup
SetupIconFile=..\assets\vocalis.ico
UninstallDisplayIcon={app}\Vocalis.exe
Compression=lzma2
SolidCompression=yes

[Files]
Source: "..\dist\Vocalis\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Vocalis"; Filename: "{app}\Vocalis.exe"
Name: "{autodesktop}\Vocalis"; Filename: "{app}\Vocalis.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop icon"

[Run]
Filename: "{app}\Vocalis.exe"; Description: "Start Vocalis"; Flags: nowait postinstall skipifsilent
