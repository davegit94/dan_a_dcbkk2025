"""Command line interface for the ticket manager application."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from .manager import TicketManager
from .storage import DEFAULT_STORAGE_PATH

app = typer.Typer(help="Manage events and ticket sales.")


def _get_manager(ctx: typer.Context) -> TicketManager:
    manager: TicketManager = ctx.obj["manager"]
    return manager


@app.callback()
def main(
    ctx: typer.Context,
    storage: Optional[Path] = typer.Option(
        None,
        "--storage",
        "-s",
        help="Path to the JSON file used for storing event data.",
    ),
) -> None:
    """Initialize the CLI and load event data."""

    storage_path = storage or DEFAULT_STORAGE_PATH
    ctx.obj = {"manager": TicketManager(storage_path)}


@app.command("create-event")
def create_event(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Name of the event."),
    date: str = typer.Argument(..., help="Event date in ISO format (YYYY-MM-DD)."),
    capacity: int = typer.Argument(..., help="Maximum number of tickets available."),
) -> None:
    """Create a new event."""

    manager = _get_manager(ctx)
    try:
        event = manager.create_event(name=name, date=date, capacity=capacity)
        typer.echo(f"Created event '{event.name}' on {event.date} with capacity {event.capacity}.")
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error


@app.command("list-events")
def list_events(ctx: typer.Context) -> None:
    """Display all events."""

    manager = _get_manager(ctx)
    events = manager.list_events()
    if not events:
        typer.echo("No events found.")
        return
    for event in events:
        typer.echo(
            f"{event.name} ({event.date}) - Capacity: {event.capacity}, "
            f"Sold: {event.tickets_sold}, Remaining: {event.remaining_tickets()}"
        )


@app.command("buy")
def buy_tickets(
    ctx: typer.Context,
    event_name: str = typer.Argument(..., help="Name of the event."),
    purchaser: str = typer.Argument(..., help="Name of the ticket purchaser."),
    quantity: int = typer.Argument(..., help="Number of tickets to buy."),
) -> None:
    """Purchase tickets for an event."""

    manager = _get_manager(ctx)
    try:
        purchase = manager.purchase_tickets(event_name, purchaser, quantity)
        typer.echo(
            f"Sold {purchase.quantity} ticket(s) for '{event_name}' to {purchase.purchaser}."
        )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error


@app.command("refund")
def refund_tickets(
    ctx: typer.Context,
    event_name: str = typer.Argument(..., help="Name of the event."),
    purchaser: str = typer.Argument(..., help="Name of the ticket purchaser."),
    quantity: int = typer.Argument(..., help="Number of tickets to refund."),
) -> None:
    """Refund tickets for an event."""

    manager = _get_manager(ctx)
    try:
        remaining_purchase = manager.refund_tickets(event_name, purchaser, quantity)
        typer.echo(
            f"Refunded {quantity} ticket(s) for '{event_name}' from {purchaser}. "
            f"Remaining for purchaser: {remaining_purchase.quantity}."
        )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error


@app.command("summary")
def summary(ctx: typer.Context) -> None:
    """Print a summary of all events."""

    manager = _get_manager(ctx)
    for line in manager.event_summary():
        typer.echo(line)


if __name__ == "__main__":
    app()
