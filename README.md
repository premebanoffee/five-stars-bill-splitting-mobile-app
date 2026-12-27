# Five Stars: Bill Splitting & Peer-to-Peer Balances

A Python app that reads a photo of a receipt, works out who owes what, and records the balances between friends.

**[Watch the demo](https://youtu.be/OhhXDNTXclM)**

## Features

- **Receipt scanning:** photograph or upload a receipt, and the app extracts each item and price.
- **Two ways to split:** equally, or by who ate what, with tax and tip applied proportionally.
- **Shared balances:** a split request updates both people's balances and your transaction history.
- **Contacts:** search, sort, and pin friends, and see what each one owes.
- **Price estimator:** photograph an object and get an estimated value from Google Gemini.

The app tracks balances only. It does not move real money.

## How receipt scanning works

1. The photo is compressed to about 200 KB and sent to an OCR API, which returns each word with its position.
2. Words at a similar height are grouped into lines, which rebuilds the rows of the receipt.
3. Lines with a price become items. Totals, tax, and tip are filtered out by keyword.
4. Each item's cost, plus tax and tip, is divided among the people who shared it.

## Built with

Python, Flet (UI), MongoDB, OpenCV, API Ninjas OCR, Google Gemini

## Run it

Requires Python 3.10+, a MongoDB database, and API keys for API Ninjas and Google Gemini.

```
pip install -r requirements.txt
cp .env.example .env      # then fill in your own values
flet run                  # add --web to run in a browser
```

Try it with `docs/sample_receipt.jpg`. Run the tests with `pytest`.

## Project structure

```
src/
  main.py                 app shell and navigation
  backend.py              MongoDB reads and writes
  billSplitAPICall.py     image compression and OCR request
  billSplitBillCalc.py    turns OCR output into items and a total
  billSplitFunctions.py   split calculations
  camera.py               webcam capture
  pages/                  one file per screen
tests/                    receipt parsing and split calculations
```

## Limitations

- Receipts must show a `$` before each price.
- There is no login: the app runs as one demo user, set in `src/constants.py`.
- Shares are rounded to the cent, so they can differ from the bill by a cent or two.

## Team

Built by a team of three at Carnegie Mellon University as a 15-112 term project, April 2025.

- **Preme:** receipt scanning, bill splitting, send/request logic, camera
- **Stanley:** database layer, Gemini integration, contacts logic
- **Cade:** interface design, navigation, profile and account screens

See [detailed contributions](docs/contributions.txt) and [sources, including AI assistance](docs/citations.txt).
