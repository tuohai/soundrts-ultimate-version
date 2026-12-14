"""Per-server player records: matches played, wins, losses, best score.

There is no account system: a player is identified by the login they type
when they connect.  These records are therefore only "this server's
history for this name" -- the player list says so, and nothing here is a
proof of identity.

The file is a small JSON document in the user folder of the server::

    {
      "zhangsan": {"games": 12, "wins": 7, "losses": 4, "draws": 1,
                   "best_score": 640, "total_score": 5210,
                   "last_seen": 1765300000.0,
                   "friend_codes": ["ABC123"]}
    }

Writes go through a temporary file and ``os.replace`` so that a crash in
the middle of a save cannot truncate the history.  A broken file is
ignored (the records start again from empty) instead of crashing the
server.
"""

from __future__ import annotations

import json
import os
import time
from typing import Dict, Optional

from .lib.log import warning
from .paths import CONFIG_DIR_PATH

RECORDS_FILENAME = "server_player_records.json"

#: How many friend codes a name can remember (one per installation).
MAX_FRIEND_CODES = 8


def records_path(directory: Optional[str] = None) -> str:
    return os.path.join(directory or CONFIG_DIR_PATH, RECORDS_FILENAME)


def empty_record() -> dict:
    return {
        "games": 0,
        "wins": 0,
        "losses": 0,
        "draws": 0,
        "best_score": 0,
        "total_score": 0,
        "last_seen": 0.0,
        "friend_codes": [],
    }


def normalize_record(data) -> dict:
    record = empty_record()
    if not isinstance(data, dict):
        return record
    for key in ("games", "wins", "losses", "draws", "best_score", "total_score"):
        try:
            record[key] = max(0, int(data.get(key, 0) or 0))
        except (TypeError, ValueError):
            record[key] = 0
    try:
        record["last_seen"] = float(data.get("last_seen", 0.0) or 0.0)
    except (TypeError, ValueError):
        record["last_seen"] = 0.0
    codes = data.get("friend_codes") or []
    if isinstance(codes, str):
        codes = [codes]
    record["friend_codes"] = [str(c) for c in list(codes)[-MAX_FRIEND_CODES:] if c]
    return record


class PlayerRecords:
    """Read/write access to the server's player records."""

    def __init__(self, directory: Optional[str] = None, clock=None):
        self.directory = directory
        self._clock = clock or time.time
        self._data: Optional[Dict[str, dict]] = None

    # -- persistence -----------------------------------------------------

    @property
    def path(self) -> str:
        return records_path(self.directory)

    def _load(self) -> Dict[str, dict]:
        if self._data is not None:
            return self._data
        data: Dict[str, dict] = {}
        try:
            with open(self.path, encoding="utf-8") as f:
                raw = json.load(f)
        except FileNotFoundError:
            raw = {}
        except (OSError, json.JSONDecodeError):
            warning("couldn't read player records: %s", self.path)
            raw = {}
        if isinstance(raw, dict):
            for login, record in raw.items():
                data[str(login)] = normalize_record(record)
        self._data = data
        return data

    def _save(self) -> None:
        data = self._load()
        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
                f.write("\n")
            os.replace(tmp, self.path)
        except OSError:
            warning("couldn't write player records: %s", self.path)

    # -- queries ---------------------------------------------------------

    def get(self, login: str) -> dict:
        record = self._load().get(login)
        return normalize_record(record) if record else empty_record()

    def win_rate(self, login: str) -> Optional[int]:
        """Win percentage, or ``None`` when no match was decided yet."""
        record = self.get(login)
        decided = record["wins"] + record["losses"]
        if decided <= 0:
            return None
        return int(round(record["wins"] * 100.0 / decided))

    def login_of_friend_code(self, code: str) -> Optional[str]:
        code = (code or "").strip().upper()
        if not code:
            return None
        for login, record in self._load().items():
            if code in (record.get("friend_codes") or []):
                return login
        return None

    def logins(self):
        return sorted(self._load())

    # -- updates ---------------------------------------------------------

    def touch(self, login: str) -> dict:
        """Remember that this name connected (last seen time)."""
        data = self._load()
        record = normalize_record(data.get(login))
        record["last_seen"] = self._clock()
        data[login] = record
        return record

    def add_friend_code(self, login: str, code: str) -> None:
        code = (code or "").strip().upper()
        if not code:
            return
        data = self._load()
        record = normalize_record(data.get(login))
        codes = [c for c in record["friend_codes"] if c != code]
        codes.append(code)
        record["friend_codes"] = codes[-MAX_FRIEND_CODES:]
        data[login] = record
        self._save()

    def record_match(self, login: str, outcome: str, score: int = 0) -> dict:
        """Add one finished match.

        ``outcome`` is ``"win"``, ``"loss"`` or ``"draw"``.  ``score`` is the
        end-of-game score when the client reported one (0 otherwise).
        """
        data = self._load()
        record = normalize_record(data.get(login))
        record["games"] += 1
        if outcome == "win":
            record["wins"] += 1
        elif outcome == "loss":
            record["losses"] += 1
        else:
            record["draws"] += 1
        try:
            score = max(0, int(score))
        except (TypeError, ValueError):
            score = 0
        if score:
            record["total_score"] += score
            record["best_score"] = max(record["best_score"], score)
        record["last_seen"] = self._clock()
        data[login] = record
        self._save()
        return record
