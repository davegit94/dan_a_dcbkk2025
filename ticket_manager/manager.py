"""Business logic for managing events and ticket sales."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

from .models import Event, TicketPurchase
from .storage import DEFAULT_STORAGE_PATH, load_events, save_events


class TicketManager:
    """Provides CRUD operations for events and ticket sales."""

    def __init__(self, storage_path: Path = DEFAULT_STORAGE_PATH) -> None:
        self.storage_path = storage_path
        self.events: List[Event] = load_events(storage_path)

    # ------------------------------------------------------------------
    # Event management
    # ------------------------------------------------------------------
    def create_event(self, name: str, date: str, capacity: int) -> Event:
        """Create a new event.

        Raises:
            ValueError: If an event with the same name already exists or
                if the provided date/capacity are invalid.
        """

        if any(event.name.lower() == name.lower() for event in self.events):
            raise ValueError(f"An event named '{name}' already exists.")
        self._validate_date(date)
        self._validate_capacity(capacity)
        event = Event(name=name, date=date, capacity=capacity)
        self.events.append(event)
        self._persist()
        return event

    def list_events(self) -> List[Event]:
        """Return the list of managed events."""

        return list(self.events)

    def get_event(self, name: str) -> Optional[Event]:
        """Find an event by name."""

        for event in self.events:
            if event.name.lower() == name.lower():
                return event
        return None

    # ------------------------------------------------------------------
    # Ticket operations
    # ------------------------------------------------------------------
    def purchase_tickets(self, event_name: str, purchaser: str, quantity: int) -> TicketPurchase:
        """Sell tickets for an event."""

        event = self._require_event(event_name)
        self._validate_quantity(quantity)
        if quantity > event.remaining_tickets():
            raise ValueError("Not enough tickets remaining.")
        purchase = TicketPurchase(purchaser=purchaser, quantity=quantity)
        event.purchases.append(purchase)
        event.tickets_sold += quantity
        self._persist()
        return purchase

    def refund_tickets(self, event_name: str, purchaser: str, quantity: int) -> TicketPurchase:
        """Refund tickets for an event."""

        event = self._require_event(event_name)
        self._validate_quantity(quantity)
        matching_purchase = None
        for purchase in event.purchases:
            if purchase.purchaser.lower() == purchaser.lower():
                matching_purchase = purchase
                break
        if matching_purchase is None:
            raise ValueError(f"No purchase found for '{purchaser}'.")
        if quantity > matching_purchase.quantity:
            raise ValueError("Cannot refund more tickets than were purchased.")
        matching_purchase.quantity -= quantity
        event.tickets_sold -= quantity
        if matching_purchase.quantity == 0:
            event.purchases.remove(matching_purchase)
        self._persist()
        return matching_purchase

    # ------------------------------------------------------------------
    # Reporting helpers
    # ------------------------------------------------------------------
    def event_summary(self) -> Iterable[str]:
        """Yield summary lines for each event."""

        for event in self.events:
            yield (
                f"{event.name} ({event.date}) - Capacity: {event.capacity}, "
                f"Sold: {event.tickets_sold}, Remaining: {event.remaining_tickets()}"
            )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _persist(self) -> None:
        save_events(self.events, self.storage_path)

    def _require_event(self, name: str) -> Event:
        event = self.get_event(name)
        if event is None:
            raise ValueError(f"Event '{name}' does not exist.")
        return event

    @staticmethod
    def _validate_date(value: str) -> None:
        try:
            datetime.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("Date must be in ISO format (YYYY-MM-DD or YYYY-MM-DDTHH:MM).") from exc

    @staticmethod
    def _validate_capacity(capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be a positive integer.")

    @staticmethod
    def _validate_quantity(quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
