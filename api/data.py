import json
from pathlib import Path


def _resolve(filename):
    return Path(__file__).parent / filename


# ── Events ──────────────────────────────────────────────

def read_events():
    try:
        with open(_resolve("events.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def write_events(data):
    with open(_resolve("events.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Members ─────────────────────────────────────────────

def read_members():
    try:
        with open(_resolve("members.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def write_members(data):
    with open(_resolve("members.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Registrations ───────────────────────────────────────

def read_registrations():
    try:
        with open(_resolve("registrations.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def write_registrations(data):
    with open(_resolve("registrations.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Helpers ─────────────────────────────────────────────

def next_id(items):
    if not items:
        return 1
    return max(item["id"] for item in items) + 1
