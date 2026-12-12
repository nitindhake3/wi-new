 # 🤖 Google Form Auto-Fill Bot (Local Automation)
   
Designed specifically for restricted Google Forms requiring `@kalvium.community` Google Account authentication. Automatically submits your form locally every weekday (**Monday to Friday**) at **11:00 AM IST** using Windows Task Scheduler.
            
--- 

## ⚡ Quick 1-Click Setup & Usage

Everything is configured to run locally on your laptop without any cloud dependencies.

### 1. One-Time Login (If needed)
- Double-click **`login_setup.bat`**.
- A Chrome browser opens with your Google Form.
- Log into your `nitin.dhake.s73@kalvium.community` account.
- Once you see the form, return to the terminal and press **ENTER**.
- Your session is permanently saved locally in `browser_profile/`.

---

### 2. Turn On Monday–Friday Automation
- Double-click **`setup_windows_scheduler.bat`**.
- This registers the scheduled task **`DailyKalviumWIFormBot`** in Windows Task Scheduler.
- **Schedule**: Every weekday (**Monday to Friday**) at **11:00 AM IST**.
- **Silent Background Execution**: Runs silently in the background (`pythonw.exe`).
- **Missed Run Catch-up**: If your laptop is asleep or powered off at 11:00 AM, it will automatically run and submit when you turn your laptop on.
- **Duplicate Prevention**: Only submits once per day.

---

### 3. Test Immediately (Manual Run)
- Double-click **`run_bot.bat`** anytime to test form submission immediately.

---

### 4. Stop the Bot
- Double-click **`stop_bot.bat`** whenever you want the bot to stop running.
- This immediately unregisters and deletes the scheduled task from Windows Task Scheduler.

---

## 📁 Project Structure

| File / Folder | Purpose |
| :--- | :--- |
| `setup_windows_scheduler.bat` | 1-Click to register the Mon–Fri 11:00 AM schedule |
| `run_bot.bat` | 1-Click to manually submit the form immediately |
| `stop_bot.bat` | 1-Click to stop and remove the scheduled bot |
| `login_setup.bat` | 1-Click to log into your Google Account once |
| `config.json` | Form URL, submit time, answers, and schedule settings |
| `browser_profile/` | Persistent local Chrome profile (retains login state) |
| `screenshots/` | Captures screenshots confirming form submission |
| `logs/` | Detailed logs and daily submission tracking |
