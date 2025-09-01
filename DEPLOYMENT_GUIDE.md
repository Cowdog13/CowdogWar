# CowdogWar Deployment Guide

## Distribution Methods

### 1. **Direct Download (Easiest)**
- Upload the `dist/` folder contents to file sharing service:
  - Google Drive
  - Dropbox  
  - OneDrive
  - GitHub Releases (recommended)

### 2. **GitHub Releases (Recommended)**
```bash
# Create release on GitHub
1. Go to your repository
2. Click "Releases" → "Create new release"
3. Upload these files:
   - CowdogWar-Client.exe
   - CowdogWar-Server.exe  
   - CowdogWar-LocalPlay.exe
   - PLAYER_GUIDE.md
4. Add release notes with download instructions
```

### 3. **Itch.io (Game Platform)**
- Upload to itch.io as a free game
- Great for discoverability
- Built-in download management

### 4. **Website Hosting**
- Host files on any web server
- Provide direct download links
- Include PLAYER_GUIDE.md instructions

## File Sizes
- CowdogWar-Client.exe: ~7.2MB
- CowdogWar-Server.exe: ~7.3MB  
- CowdogWar-LocalPlay.exe: ~7.2MB
- **Total package: ~22MB**

## What Players Get
✅ **No installation required** - Just download and run
✅ **No Python needed** - Completely standalone
✅ **Works on Windows 10/11** - 64-bit systems
✅ **All features included** - Multiplayer, local play, chat

## Player Instructions

### Simple Instructions for Players:
1. **Download** the .exe file for your preferred mode
2. **Run** the executable (click "Run anyway" if Windows warns)
3. **Follow** the on-screen prompts
4. **Play!**

### For Hosts:
- May need to configure firewall/router for internet play
- Port 8888 (default) or custom port

## Distribution Package Contents

Create a zip file containing:
```
CowdogWar-v1.0/
├── CowdogWar-Client.exe
├── CowdogWar-Server.exe
├── CowdogWar-LocalPlay.exe
├── PLAYER_GUIDE.md
└── README.txt (quick start instructions)
```

## Security Notes
- Executables are unsigned (will show Windows warning)
- Players need to click "More info" → "Run anyway"
- Consider code signing certificate for professional distribution

## Free Hosting Options
1. **GitHub Releases** - Best for developers
2. **Google Drive** - Easy sharing with direct links
3. **Dropbox** - Public folder sharing
4. **Itch.io** - Game-focused platform
5. **Personal website** - If you have one

## Marketing Copy

**"CowdogWar - Free Multiplayer Card Game"**
- No installation required
- Play with friends online
- Based on classic War card game
- Special cards add strategy
- Windows compatible
- Completely free