# Microsoft Edge Auto Search System

Automated Bing search system for Microsoft Rewards that runs on schedules:
- **Account 1**: 12:00 AM - 2:00 AM
- **Account 2**: 3:00 AM - 5:00 AM

## Setup Instructions

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Accounts

Edit `config.json` and replace with your account credentials:

```json
{
    "accounts": [
        {
            "name": "Account 1",
            "email": "your_email_1@outlook.com",
            "password": "your_password_1",
            "schedule": {
                "start_hour": 0,
                "end_hour": 2
            }
        },
        {
            "name": "Account 2",
            "email": "your_email_2@outlook.com",
            "password": "your_password_2",
            "schedule": {
                "start_hour": 3,
                "end_hour": 5
            }
        }
    ],
    "settings": {
        "searches_per_session": 35,
        "delay_between_searches_min": 5,
        "delay_between_searches_max": 15,
        "edge_profile_path": "",
        "headless_mode": false
    }
}
```

### 3. Choose a Running Method

#### Option A: Windows Task Scheduler (Recommended)

1. Run `setup_tasks.bat` as Administrator
2. The system will automatically run searches at scheduled times
3. To remove: Run `remove_tasks.bat` as Administrator

#### Option B: Python Scheduler

Run the scheduler script to keep it running in background:
```bash
python scheduler.py
```

### 4. Test Run

To manually test the system:

```bash
# Run for Account 1
python auto_search.py --account 0

# Run for Account 2
python auto_search.py --account 1

# Or use scheduler with immediate execution
python scheduler.py --run-now --account 0
```

## Files Description

| File | Description |
|------|-------------|
| `auto_search.py` | Main automation script with Edge browser control |
| `scheduler.py` | Time-based scheduler for running sessions |
| `search_words.py` | Random search term generator |
| `config.json` | Account credentials and settings |
| `setup_tasks.bat` | Windows Task Scheduler setup (run as Admin) |
| `remove_tasks.bat` | Remove scheduled tasks (run as Admin) |
| `requirements.txt` | Python dependencies |

## Configuration Options

| Setting | Description | Default |
|---------|-------------|---------|
| `searches_per_session` | Number of searches per account | 60 |
| `delay_between_searches_min` | Minimum delay between searches (seconds) | 5 |
| `delay_between_searches_max` | Maximum delay between searches (seconds) | 10 |
| `edge_profile_path` | Custom Edge profile path (optional) | "" |
| `headless_mode` | Run browser without GUI | false |

## Logs

Check `auto_search.log` and `scheduler.log` for execution history and debugging.

## Troubleshooting

### Login Issues
- Make sure your email and password are correct
- If using 2FA, you may need to create an app-specific password
- Try logging in manually first to check for any security prompts

### Browser Issues
- Ensure Microsoft Edge is installed
- The script auto-downloads the correct Edge WebDriver
- If issues persist, try setting `headless_mode` to `false`

### Task Scheduler Issues
- Make sure to run `setup_tasks.bat` as Administrator
- Check Task Scheduler to verify tasks are created
- Ensure Python is in your system PATH

## Note

This tool is for educational purposes. Use responsibly and in accordance with Microsoft's Terms of Service.
