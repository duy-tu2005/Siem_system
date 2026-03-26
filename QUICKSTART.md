# SIEM System - Quick Start Guide

## ⚡ 5-Minute Setup

### 1️⃣ Install Dependencies (Once)

**Option A: Automated Setup (Windows)**
```powershell
.\setup.bat
```

**Option B: Manual Setup**
```powershell
# Install server dependencies
cd server
pip install -r requirements.txt

# Install client dependencies
cd ..\client
pip install -r requirements.txt
```

---

### 2️⃣ Start the System

Open **3 PowerShell/CMD windows** and run in each:

**Terminal 1 - Server:**
```powershell
cd server
python app.py
```
✓ You should see: `SIEM Server starting on http://localhost:5000`

**Terminal 2 - Agent (requires Admin on Windows):**
```powershell
# Run PowerShell as Administrator
cd client
python agent.py
```
✓ You should see: `Sent X events to server` every 10 seconds

**Terminal 3 - Test Data (Optional - for quick testing):**
```powershell
python test_data_gen.py
```
✓ This generates 300 sample events for testing

---

### 3️⃣ Access Dashboard

Open your browser:
```
http://localhost:5000
```

---

## 🎯 What You'll See

```
┌─────────────────────────────────────────┐
│ 📊 SIEM Dashboard                       │
├─────────────────────────────────────────┤
│                                         │
│  Total Logs: 1,234    Hosts: 4         │
│  Channels: 3          Errors: 45        │
│                                         │
│  [Filters]                             │
│  Host: [WIN-01]  Channel: [System]    │
│  Level: [All]    Search: [________]   │
│  [🔍 Search] [Clear]                  │
│                                         │
│  ┌─────────────────────────────────┐  │
│  │ Timestamp │ Host │ Channel │ ... │  │
│  ├─────────────────────────────────┤  │
│  │ 10:15:22  │ WIN  │ System  │ ... │  │
│  │ 10:15:01  │ WIN  │ AppLog  │ ... │  │
│  └─────────────────────────────────┘  │
│                                         │
└─────────────────────────────────────────┘
```

---

## 📝 Usage Examples

### View All Logs
- Click "Search" (shows last 100 logs)

### Filter by Host
1. Select host from dropdown
2. Click "Search"

### Find Errors
1. Select Level = "Error"
2. Click "Search"

### Search by Keyword
1. Type "EventLog" in search box
2. Click "Search"

### Load More Results
- Click "Load More" button at bottom

---

## 🐛 Troubleshooting

### "Connection refused" when opening dashboard
- Ensure server is running: Check Terminal 1
- Port 5000 in use? Run: `netstat -ano | findstr :5000`

### Agent says "Cannot reach server"
- Is server running? Check `http://localhost:5000/health` in browser
- Firewall blocking port 5000?

### "No logs to display" 
- Click "Search" to load logs
- If still empty, use test data generator:
  ```powershell
  python test_data_gen.py
  ```

### No Windows logs being collected
- Agent must run as **Administrator**
- Check Windows Event Viewer works: `eventvwr.msc`

### Port 5000 already in use
```powershell
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

---

## 📊 API Reference

All endpoints are available at `http://localhost:5000`

### GET /stats
```json
{
  "total_logs": 1234,
  "total_hosts": 3,
  "total_channels": 2,
  "by_level": {
    "Error": 45,
    "Warning": 120,
    "Information": 1069
  }
}
```

### GET /logs?host=WIN-01&limit=10
Returns array of logs with filtering

### POST /ingest
```json
{
  "host": {"name": "WIN-01"},
  "source_type": "windows_eventlog", 
  "events": [...]
}
```

---

## 🗂️ File Structure

```
siem_system/
├── client/
│   ├── agent.py              ← Main Windows log collector
│   ├── requirements.txt
│   └── agent_state.json      ← Generated: tracks last log ID
│
├── server/
│   ├── app.py                ← Flask API & database
│   ├── index.html            ← Dashboard (opened at /)
│   ├── requirements.txt
│   └── siem.db               ← Generated: SQLite database
│
├── test_data_gen.py          ← Generate sample logs
├── setup.bat                 ← Windows setup script
├── QUICKSTART.md             ← This file
└── README.md                 ← Full documentation
```

---

## 🔧 Configuration

Edit these files to customize:

**agent.py** (line ~18):
```python
SERVER_URL = "http://localhost:5000"  # Server address
POLL_INTERVAL = 10                     # Seconds between polls
```

**server/app.py** (last line):
```python
app.run(host='0.0.0.0', port=5000)    # Change port here
```

---

## 💡 Tips

- **Test without real logs**: Use `python test_data_gen.py`
- **Multiple agents**: Run agent.py from different machines
- **Large dataset**: Use test_data_gen.py multiple times
- **Database reset**: Delete `server/siem.db` to start fresh

---

## 🚀 Next Steps

1. ✓ System is running
2. Try filtering by host/channel
3. Test the search feature
4. Generate more test data: `python test_data_gen.py 50 100`
5. Check the full README.md for API details

---

**Need help?** See README.md for comprehensive documentation.
