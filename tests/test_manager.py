from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

import pytest

from ticket_manager.manager import TicketManager


@pytest.fixture()
def temp_storage(tmp_path: Path) -> Path:
    return tmp_path / "data.json"


def test_create_event(temp_storage: Path) -> None:
    manager = TicketManager(temp_storage)
    event = manager.create_event("Tech Conference", "2025-05-01", 100)

    assert event.name == "Tech Conference"
    assert event.capacity == 100
    assert manager.list_events() == [event]


def test_purchase_and_refund(temp_storage: Path) -> None:
    manager = TicketManager(temp_storage)
    manager.create_event("Music Fest", "2025-06-01", 10)

    purchase = manager.purchase_tickets("Music Fest", "Alice", 4)
    assert purchase.quantity == 4
    assert manager.get_event("Music Fest").tickets_sold == 4

    manager.refund_tickets("Music Fest", "Alice", 2)
    event = manager.get_event("Music Fest")
    assert event.tickets_sold == 2
    assert event.remaining_tickets() == 8


def test_purchase_validation(temp_storage: Path) -> None:
    manager = TicketManager(temp_storage)
    manager.create_event("Comedy Night", "2025-07-01", 5)

    with pytest.raises(ValueError):
        manager.purchase_tickets("Comedy Night", "Bob", 6)
