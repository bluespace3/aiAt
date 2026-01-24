# Auto-saver Task Scheduler Setup

To automatically start the auto-saver when you log into Windows:

## Manual Setup (Recommended)

1. **Open Task Scheduler:**
   - Press `Win + R`, type `taskschd.msc`, press Enter

2. **Create Basic Task:**
   - Click "Create Basic Task..." in the right panel
   - Name: `AI Pet Auto-Saver`
   - Description: `Automatically backup code every 30 minutes`

3. **Trigger:**
   - Select "When I log on"
   - Click Next

4. **Action:**
   - Select "Start a program"
   - Program/script: `D:\code\py\aiAt\.scripts\start_auto_saver.bat`
   - Start in: `D:\code\py\aiAt`
   - Click Next, then Finish

## Alternative: Run Manually

If you prefer to start it manually each time:
```cmd
cd D:\code\py\aiAt
.scripts\start_auto_saver.bat
```

The script will run in the background and create commits every 30 minutes when changes are detected.

## Verification

After setup, check:
- `.scripts\auto_saver.log` for activity logs
- `git log` to see auto-save commits
- Task Manager to ensure the Python process is running

## Stopping the Auto-Saver

- **Manual start:** Close the command window or kill the Python process in Task Manager
- **Task Scheduler:** Disable or delete the scheduled task in Task Scheduler