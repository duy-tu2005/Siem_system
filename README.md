# Minimal SIEM System

A minimal three-tier SIEM (Security Information and Event Management) system for collecting, storing, and analyzing Windows Event Logs.

## Architecture

```
┌──────────────────┐         ┌──────────────────┐         ┌──────────────────┐
│  Agent (Client)  │         │  Server (API)    │         │  UI (Web)        │
│                  │ ─POST──> │                  │         │                  │
│ Collect Win Logs │  JSON    │ - /ingest        │ <─REST─ │ - View logs     │
│ Convert to JSON  │          │ - /logs          │         │ - Search        │
│                  │          │ - /stats         │         │ - Filter        │
└──────────────────┘         └──────────────────┘         └──────────────────┘
    Windows                  SQLite Database
  Event Logs
```

## Components

### 1. Agent (Client)
**File**: `client/agent.py`

- Collects Windows Event Logs from `System` and `Application` channels
- Converts events to JSON format
- Sends to server via HTTP POST to `/ingest` endpoint
- Tracks last processed record to avoid duplicates
- Polls every 10 seconds for new events

**Payload Format**:
```json
{
  "host": {
    "name": "WIN-01"
  },
  "source_type": "windows_eventlog",
  "events": [
    {
      "timestamp": "2026-03-25T10:15:00Z",
      "channel": "System",
      "event_id": 6005,
      "level": "Information",
      "provider": "EventLog",
      "message": "The Event log service was started."
    }
  ]
}
```

### 2. Server (API)
**File**: `server/app.py`

Endpoints:
- **POST /ingest** - Receive and store event logs
- **GET /logs** - Query logs with filtering
  - Query params: `host`, `channel`, `event_id`, `keyword`, `start_time`, `end_time`, `limit`, `offset`
- **GET /hosts** - List all hosts
- **GET /channels** - List all channels (per host)
- **GET /stats** - Get statistics (total logs, hosts, channels, by level)
- **GET /health** - Health check

Database: SQLite (auto-created at `server/siem.db`)

### 3. UI (Web)
**File**: `server/index.html`

- Dashboard with statistics
- Log table with sorting and pagination
- Filters: Host, Channel, Level, Keyword search
- Bootstrap styled (responsive)

## Setup & Installation

### Prerequisites
- Python 3.7+
- Windows (for agent)
- Modern web browser

### Step 1: Install Server Dependencies

```powershell
cd server
pip install -r requirements.txt
```

### Step 2: Install Agent Dependencies

```powershell
cd ..\client
pip install -r requirements.txt

# After pywin32 installation, run:
python -m pip install --upgrade pywin32
python Scripts/pywinusb.py -install  # or manually register with: pip install pywin32 && python -c "import win32api"
```

## Running

### Terminal 1: Start the Server

```powershell
cd server
python app.py
```

Expected output:
```
SIEM Server starting on http://localhost:5000
```

### Terminal 2: Access the Dashboard

Open your browser:
```
http://localhost:5000/index.html
```

Or use a simple HTTP server to serve the file separately:
```powershell
# From server directory
python -m http.server 8080
# Then visit http://localhost:8080/index.html (but API calls will hit localhost:5000)
```

### Terminal 3: Start the Agent

```powershell
cd client
python agent.py
```

Expected output:
```
Starting SIEM Agent (ID: YOUR-MACHINE-NAME)
Server: http://localhost:5000
Polling interval: 10s
--------------------------------------------------
[TIMESTAMP] Sent X events to server
```

## Usage

1. **View Dashboard**: Open `http://localhost:5000/index.html`
2. **Search Logs**: 
   - Use "Host" dropdown to filter by computer
   - Select "Channel" (System/Application)
   - Choose "Level" (Error/Warning/Information)
   - Type keyword to search in messages
3. **Load More**: Click "Load More" button to paginate through results
4. **View Stats**: Cards at top show total logs, hosts, channels, and errors

## Example Queries

### Get all Error logs from a specific host
```
URL: http://localhost:5000/logs?host=WIN-01&level=Error
```

### Get logs from System channel in last 24 hours
```
URL: http://localhost:5000/logs?channel=System&start_time=2026-03-24T00:00:00Z&end_time=2026-03-25T00:00:00Z
```

### Search for specific event ID
```
URL: http://localhost:5000/logs?event_id=6005
```

### Search with keyword
```
URL: http://localhost:5000/logs?keyword=service&limit=50
```

## Database Schema

```sql
CREATE TABLE logs (
    id INTEGER PRIMARY KEY,
    host_name TEXT,
    source_type TEXT,
    timestamp TEXT,
    channel TEXT,
    event_id INTEGER,
    level TEXT,
    provider TEXT,
    message TEXT,
    received_at TIMESTAMP
);
```

## Troubleshooting

### Agent fails to connect
- Ensure server is running on `http://localhost:5000`
- Check firewall allows port 5000
- Verify URL in `agent.py` (line 18)

### Agent fails to read Windows logs
- Run PowerShell as **Administrator**
- Ensure `pywin32` is properly installed
- Check Windows Event Viewer manually: `eventvwr.msc`

### UI shows "No logs to display"
- Click "Search" button to query logs
- Ensure agent has sent some logs (check server terminal)
- Set `limit=500` in URL to show more

### Port 5000 already in use
```powershell
# Find and kill process on port 5000
Get-NetTCPConnection -LocalPort 5000 | Stop-Process -Force
```

## Configuration

Edit constants in files:

**Agent** (`client/agent.py`):
- `SERVER_URL` = Server address (default: `http://localhost:5000`)
- `POLL_INTERVAL` = How often to check for new logs (default: 10 seconds)
- `BATCH_SIZE` = Max events per request (default: 100)

**Server** (`server/app.py`):
- `DB_PATH` = Database file location
- Port: 5000 (change in `if __name__` section)

## Features Not Included (For Future)

- Authentication/Authorization
- Log retention policies
- Alerts and rules
- Multi-threading for high-volume ingestion
- Dashboard real-time updates (WebSocket)
- Log forwarding to other systems
- Performance optimization for millions of logs
- Encryption in transit or at rest

## Testing

### Test with curl

```powershell
# Test health
curl http://localhost:5000/health

# Get stats
curl http://localhost:5000/stats | ConvertFrom-Json

# Send sample event
$body = @{
    host = @{ name = "TEST-HOST" }
    source_type = "windows_eventlog"
    events = @(
        @{
            timestamp = "2026-03-25T10:00:00Z"
            channel = "System"
            event_id = 1000
            level = "Information"
            provider = "TestProvider"
            message = "Test event"
        }
    )
} | ConvertTo-Json

curl -X POST http://localhost:5000/ingest `
  -ContentType "application/json" `
  -Body $body

# Query logs
curl "http://localhost:5000/logs?limit=10" | ConvertFrom-Json
```

## License

Minimal SIEM System - No license specified
