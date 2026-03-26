#!/usr/bin/env python3
"""
Test Data Generator - Creates sample logs for testing SIEM without collecting real Windows logs
"""

import json
import requests
from datetime import datetime, timedelta
import random
import time

SERVER_URL = "http://localhost:5000"
INGEST_ENDPOINT = f"{SERVER_URL}/ingest"

# Sample data
HOSTS = ["WIN-01", "WIN-02", "WIN-PROD-01", "WIN-PROD-02"]
CHANNELS = ["System", "Application", "Security"]
PROVIDERS = [
    "EventLog", "Service Control Manager", "NTFS", "Kernel-General",
    "Application", "ASP.NET", "SQL Server", "Exchange", "Windows Update"
]
LEVELS = ["Error", "Warning", "Information", "Verbose"]
MESSAGES = [
    "The {provider} service started successfully",
    "A critical error occurred in {provider}",
    "Warning: {provider} is running low on resources",
    "The {provider} service encountered an exception",
    "Performance degradation in {provider}",
    "Unexpected termination of {provider}",
    "Scheduled maintenance completed for {provider}",
    "Backup operation failed for {provider}",
    "Security audit event from {provider}",
    "Timeout waiting for {provider} response",
]
EVENT_IDS = [1, 4, 6005, 6006, 7001, 7002, 10000, 11707, 20001, 25890]

def generate_sample_event():
    """Generate a random sample event"""
    now = datetime.utcnow()
    hours_back = random.randint(0, 24)
    minutes_back = random.randint(0, 59)
    
    timestamp = now - timedelta(hours=hours_back, minutes=minutes_back)
    timestamp_str = timestamp.isoformat() + "Z"
    
    provider = random.choice(PROVIDERS)
    message_template = random.choice(MESSAGES)
    message = message_template.format(provider=provider)
    
    return {
        "timestamp": timestamp_str,
        "channel": random.choice(CHANNELS),
        "event_id": random.choice(EVENT_IDS),
        "level": random.choice(LEVELS),
        "provider": provider,
        "message": message
    }

def send_batch(host, events):
    """Send a batch of events to server"""
    payload = {
        "host": {
            "name": host
        },
        "source_type": "windows_eventlog",
        "events": events
    }
    
    try:
        response = requests.post(
            INGEST_ENDPOINT,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"✓ Sent {len(events)} events from {host}")
            return True
        else:
            print(f"✗ Error from server: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot reach server at {INGEST_ENDPOINT}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def generate_test_data(num_batches=5, events_per_batch=50):
    """Generate and send test data"""
    print("=" * 60)
    print("SIEM Test Data Generator")
    print("=" * 60)
    print(f"Server: {SERVER_URL}")
    print(f"Generating: {num_batches} batches × {events_per_batch} events")
    print("=" * 60)
    print()
    
    success_count = 0
    
    for batch_num in range(num_batches):
        host = random.choice(HOSTS)
        events = [generate_sample_event() for _ in range(events_per_batch)]
        
        if send_batch(host, events):
            success_count += 1
        
        # Small delay between batches
        time.sleep(0.5)
    
    print()
    print("=" * 60)
    print(f"Completed: {success_count}/{num_batches} batches sent successfully")
    print()
    print("Dashboard: http://localhost:5000")
    print("=" * 60)

if __name__ == "__main__":
    import sys
    
    num_batches = 10
    events_per_batch = 30
    
    if len(sys.argv) > 1:
        try:
            num_batches = int(sys.argv[1])
        except:
            pass
    
    if len(sys.argv) > 2:
        try:
            events_per_batch = int(sys.argv[2])
        except:
            pass
    
    generate_test_data(num_batches, events_per_batch)
