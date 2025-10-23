# Event Ticket Manager

A simple command-line application to manage events and ticket sales. It lets you
create events, list them, sell tickets, process refunds, and view summaries. The
data is stored in a JSON file so you can easily persist and inspect it.

## Requirements

- Python 3.9+
- [Typer](https://typer.tiangolo.com/) (install automatically when using the
  provided `requirements.txt`)

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the CLI with Python:

```bash
python -m ticket_manager.cli [OPTIONS] COMMAND [ARGS]...
```

By default, the application stores data in `ticket_data.json` in the current
working directory. You can change the storage file with the `--storage` option.

### Commands

- `create-event NAME DATE CAPACITY`
  - Create a new event.
  - `DATE` should be in ISO format (e.g. `2025-06-01`).
- `list-events`
  - Show all events with their capacity and ticket counts.
- `buy EVENT_NAME PURCHASER QUANTITY`
  - Sell tickets for an event.
- `refund EVENT_NAME PURCHASER QUANTITY`
  - Refund tickets for a purchaser.
- `summary`
  - Print a concise overview for each event.

### Example Session

```bash
python -m ticket_manager.cli create-event "Tech Conference" 2025-05-01 250
python -m ticket_manager.cli buy "Tech Conference" "Alice" 3
python -m ticket_manager.cli summary
```

## Running Tests

```bash
pytest
```
