"""
State management for the SIEM agent.
"""

import json
from pathlib import Path


class AgentState:
    def __init__(self, state_file: Path):
        self.state_file = state_file
        self.channels = self._load_channels()
        self.files = self._load_files()

    def _load_channels(self):
        if self.state_file.exists():
            try:
                with open(self.state_file, encoding="utf-8") as file:
                    data = json.load(file)
                    channels = data.get("channels")
                    if isinstance(channels, dict):
                        return {
                            str(channel): int(record_id)
                            for channel, record_id in channels.items()
                        }
                    legacy_record_id = data.get("last_record_id")
                    if legacy_record_id is not None:
                        record_id = int(legacy_record_id)
                        return {
                            "System": record_id,
                            "Application": record_id,
                        }
            except (OSError, ValueError, TypeError):
                pass
        return {}

    def get_last_record_id(self, channel: str) -> int:
        return self.channels.get(channel, 0)

    def set_last_record_id(self, channel: str, record_id: int):
        self.channels[channel] = int(record_id)

    def _load_files(self):
        if self.state_file.exists():
            try:
                with open(self.state_file, encoding="utf-8") as file:
                    data = json.load(file)
                    files = data.get("files")
                    if isinstance(files, dict):
                        return {
                            str(file_key): int(offset)
                            for file_key, offset in files.items()
                        }
            except (OSError, ValueError, TypeError):
                pass
        return {}

    def get_file_offset(self, file_key: str) -> int:
        return self.files.get(file_key, 0)

    def set_file_offset(self, file_key: str, offset: int):
        self.files[file_key] = int(offset)

    def save(self):
        payload = {
            "channels": self.channels,
            "files": self.files,
        }
        with open(self.state_file, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
