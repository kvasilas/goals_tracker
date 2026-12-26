"""Reads and writes logged amounts, one CSV file per goal."""

import csv
import logging
import os
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

HEADER = "id,timestamp,amount\n"
MAX_AMOUNT = 1_000_000

log = logging.getLogger(__name__)


class InvalidAmount(ValueError):
    pass


@dataclass(frozen=True)
class Entry:
    id: str
    timestamp: datetime
    amount: float


def parse_amount(raw, decimals: int) -> float:
    try:
        if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
            raise InvalidOperation
        amount = Decimal(str(raw).strip())
        if not amount.is_finite():
            raise InvalidOperation
    except InvalidOperation:
        raise InvalidAmount("Enter a number.") from None
    if amount <= 0:
        raise InvalidAmount("Enter a number above 0.")
    if amount > MAX_AMOUNT:
        raise InvalidAmount("That number is too large.")
    if amount != round(amount, decimals):
        raise InvalidAmount("Enter a whole number." if decimals == 0
                            else f"Use at most {decimals} decimal places.")
    return _number(amount)


class EntryStore:
    def __init__(self, folder):
        self.folder = Path(folder)
        self._lock = threading.Lock()

    def read(self, goal_id: str) -> list[Entry]:
        with self._lock:
            lines = self._lines(goal_id)
        return [entry for line in lines if (entry := _parse(line, goal_id))]

    def add(self, goal_id: str, amount: float, when: datetime) -> Entry:
        entry = Entry(uuid.uuid4().hex[:12], when.replace(microsecond=0), amount)
        line = f"{entry.id},{entry.timestamp.isoformat()},{amount}\n"
        with self._lock:
            path = self._path(goal_id)
            self.folder.mkdir(parents=True, exist_ok=True)
            existing = path.read_bytes() if path.exists() else b""
            if not existing:
                line = HEADER + line
            elif not existing.endswith(b"\n"):
                # A power cut can leave a partial line. Don't join onto it.
                line = "\n" + line
            with path.open("a", encoding="utf-8", newline="") as file:
                file.write(line)
                file.flush()
                os.fsync(file.fileno())
        return entry

    def delete(self, goal_id: str, entry_id: str) -> bool:
        with self._lock:
            lines = self._lines(goal_id)
            kept = [line for line in lines
                    if not ((entry := _parse(line, goal_id)) and entry.id == entry_id)]
            if len(kept) == len(lines):
                return False
            path = self._path(goal_id)
            # Write a full copy, then swap it in, so a crash can't lose the file.
            temporary = path.with_suffix(".tmp")
            with temporary.open("w", encoding="utf-8", newline="") as file:
                file.write(HEADER + "".join(line + "\n" for line in kept))
                file.flush()
                os.fsync(file.fileno())
            temporary.replace(path)
        return True

    def _path(self, goal_id: str) -> Path:
        return self.folder / f"{goal_id}.csv"

    def _lines(self, goal_id: str) -> list[str]:
        path = self._path(goal_id)
        if not path.exists():
            return []
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        return [line for line in lines if line.strip() and line != HEADER.strip()]


def _parse(line: str, goal_id: str) -> Entry | None:
    try:
        entry_id, timestamp, amount = next(csv.reader([line]))
        when = datetime.fromisoformat(timestamp)
        value = Decimal(amount)
        if when.tzinfo is None or not value.is_finite():
            raise ValueError
        return Entry(entry_id, when, _number(value))
    except (ValueError, InvalidOperation, csv.Error):
        log.warning("Skipping unreadable line in %s.csv: %r", goal_id, line)
        return None


def _number(value: Decimal) -> float:
    return int(value) if value == value.to_integral_value() else float(value)
