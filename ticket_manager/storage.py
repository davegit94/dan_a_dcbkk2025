"""Utilities for persisting ticket manager data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from .models import Event, TicketPurchase

DEFAULT_STORAGE_PATH = Path("ticket_data.json")


def _event_to_dict(event: Event) -> Dict:
    return {
        "name": event.name,
        "date": event.date,
        "capacity": event.capacity,
        "tickets_sold": event.tickets_sold,
        "purchases": [purchase.__dict__ for purchase in event.purchases],
    }


def _event_from_dict(data: Dict) -> Event:
    purchases = [TicketPurchase(**purchase) for purchase in data.get("purchases", [])]
    return Event(
        name=data["name"],
        date=data["date"],
        capacity=data["capacity"],
        tickets_sold=data.get("tickets_sold", 0),
        purchases=purchases,
    )


def load_events(path: Path = DEFAULT_STORAGE_PATH) -> List[Event]:
    """Load events from disk."""

    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return [_event_from_dict(event) for event in data.get("events", [])]


def save_events(events: List[Event], path: Path = DEFAULT_STORAGE_PATH) -> None:
    """Persist events to disk."""

    payload = {"events": [_event_to_dict(event) for event in events]}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
