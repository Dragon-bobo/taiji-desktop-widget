# Tai Chi Desktop Assistant

A feature-rich Windows desktop pet application that provides quick launch, note-taking, reminders, to-do list and other practical functions.

## Features

### 🚀 Quick Launch
- Support drag-and-drop to add application shortcuts
- One-click launch of frequently used programs
- Support right-click menu for renaming and deleting
- Green button design, clean and beautiful

### 📝 Quick Notes
- Quickly record ideas and notes
- Support popup recording mode
- Filter records by date (All, Day Before Yesterday, Yesterday, Today)
- Statistics of record counts by date
- Support export records

### ⏰ Timed Reminders
- Custom reminder content and interval
- Support up to 6 reminders
- Support enable/disable reminders
- Reminder log recording

### ✅ To-Do List
- Add, edit, delete to-do items
- Mark completion status
- Support priority setting
- Data persistence storage

### 💻 Computer Control
- Window control (minimize, close, always on top)
- Transparency adjustment
- Size adjustment
- Rotation speed control

### 🏥 Health Management
- Eye care (regular rest reminders)
- On-the-hour time announcement
- Customizable reminder interval and rest duration

### 🤖 AI Companion
- Joke推送
- Learning quotes
- Customizable push interval

### 🎨 Visual Effects
- Multiple effect types (golden, colorful ripple, starlight flash, etc.)
- Click effects
- Panel hover effects
- Customizable effect delay time

## System Requirements

- **Operating System**: Windows 10 / Windows 11
- **Architecture**: 64-bit
- **Memory**: 2GB or more recommended
- **Disk Space**: Approximately 100MB

## Installation Instructions

### 1. Extract Files
Extract the downloaded zip file to any directory, for example:
```
D:\Programs\TaijiPet\
```

### 2. Directory Structure
Ensure the extracted directory structure is as follows:
```
TaijiPet\
├── taiji.exe              # Main program
├── taiji_pet.png          # Desktop icon
├── taiji_pet.ico          # Program icon
├── data/                  # Data directory
└── [other dependency files]
```

### 3. Run the Program
Double-click `taiji.exe` to start the program.

### 4. Create Desktop Shortcut (Optional)
1. Right-click on desktop → New → Shortcut
2. Target location: Browse to `taiji.exe`
3. Icon: Click Change Icon, select `taiji_pet.ico`
4. Double-click the shortcut to start after completion

## Usage Instructions

### Basic Operations

#### Start Program
- Double-click `taiji.exe`
- Or use desktop shortcut

#### System Tray
- The program will display an icon in the system tray after startup
- Right-click the tray icon to access all functions
- Double-click the tray icon to show/hide the control panel

#### Control Panel
- Double-click the Tai Chi icon to open the control panel
- Contains all function settings

### Feature Usage

#### Quick Launch
1. Open control panel → Quick Launch tab
2. Drag program shortcuts to the add area
3. Click the button to launch the program
4. Right-click the button to rename or delete

#### Quick Notes
1. Open control panel → Quick Notes tab
2. Click "Add Record" button
3. Enter content in the text box
4. Auto-save
5. Use the statistics button to filter records by different dates

#### Timed Reminders
1. Open control panel → Timed Reminders tab
2. Click "Add Reminder" button
3. Set reminder content and interval
4. Check the "Enable" checkbox
5. The system will remind you at the set time

#### To-Do List
1. Open control panel → To-Do List tab
2. Click "Add Todo" button
3. Enter todo content
4. Click the checkbox to mark completion

#### Eye Care
1. Open control panel → Computer Control → Health Management tab
2. Check "Enable Eye Care"
3. Set reminder interval and rest duration
4. The system will pop up rest reminders regularly

### Advanced Settings

#### Tai Chi Settings
- **Transparency**: Adjust the transparency of the Tai Chi icon (0-100%)
- **Size**: Adjust the size of the Tai Chi icon
- **Rotation Speed**: Adjust the speed of the rotation animation
- **Effect Type**: Select the effect when clicked
- **Panel Effect**: Automatically display control panel when mouse hovers
- **Panel Delay**: Set the delay time of the panel effect
- **Window Always on Top**: Always keep on top
- **Auto-start on boot**: Automatically run when system starts

## Data Management

### Data File Location
All user data is stored in the `data/` directory:
- `config.json` - Program configuration
- `notes.json` - Quick notes
- `notes_logs.json` - Notes logs
- `quick_launch.json` - Quick launch configuration
- `todo_data.db` - To-do list database
- `xiaohua.txt` - Jokes file
- `xiuxi.jpg` - Rest reminder image
- `xuexi.txt` - Learning quotes
- `yuku.txt` - Language database file

### Backup Data
It is recommended to back up the `data/` directory regularly:
1. Close the program
2. Copy the entire `data/` directory to the backup location
3. When restoring, copy the backed-up `data/` directory back to the original location

### Export Data
- Quick notes support export to TXT file
- Timed reminders support export logs

## Common Issues

### Q1: Program cannot start
**A**:
1. Check if it is a 64-bit Windows system
2. Run as administrator
3. Check if antivirus software is blocking
4. Ensure the entire directory structure is complete

### Q2: Missing DLL file error
**A**:
- Ensure all files are in the same directory
- Do not move `taiji.exe` alone

### Q3: Data loss
**A**:
- Check if the `data/` directory exists
- Ensure the program has read/write permissions
- Check if there is a backup

### Q4: Icon display is abnormal
**A**:
- Ensure `taiji_pet.ico` is in the same directory as `taiji.exe`
- Clear Windows icon cache

### Q5: Antivirus software reports virus
**A**:
- Programs packaged with PyInstaller may be false positive
- Add to whitelist or trust zone
- This is a false positive, the program is safe

### Q6: Auto-start on boot does not work
**A**:
- Administrator permission is required
- Run the program as administrator
- Re-enable auto-start on boot in settings

## Update Log

### v1.0.0 (2026-02-19)
- ✨ Initial version release
- 🚀 Quick launch feature
- 📝 Quick notes feature
- ⏰ Timed reminders feature
- ✅ To-do list feature
- 💻 Computer control feature
- 🏥 Health management feature
- 🤖 AI companion feature
- 🎨 Multiple visual effects

## Technical Support

### System Compatibility
- ✅ Windows 10 (64-bit)
- ✅ Windows 11 (64-bit)

### Dependencies
- PyQt5 - GUI framework
- psutil - System information
- pywin32 - Windows API
- sqlite3 - Database

### Development Environment
- Python 3.9+
- PyInstaller 5.x+

## License

This software is free software, you can use and distribute it freely.

## Contact

If you have any questions or suggestions, please feel free to feedback.

---

**Tai Chi Desktop Assistant** - Make your desktop more interesting!