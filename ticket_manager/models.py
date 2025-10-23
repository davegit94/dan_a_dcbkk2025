"""Data models for the ticket manager application."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class TicketPurchase:
    """Represents a ticket purchase for an event."""

    purchaser: str
    quantity: int
    purchased_at: str = field(default_factory=lambda: datetime.utcnow().isoformat(timespec="seconds"))


@dataclass
class Event:
    """Represents a ticketed event."""

    name: str
    date: str
    capacity: int
    tickets_sold: int = 0
    purchases: List[TicketPurchase] = field(default_factory=list)

    def remaining_tickets(self) -> int:
        """Return the number of tickets still available for sale."""

        return self.capacity - self.tickets_sold
