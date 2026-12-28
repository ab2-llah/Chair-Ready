# Chair-Ready

A web app that lets barbershop customers join a queue from their phone and follow their turn, instead of waiting inside the shop. The interface is in Arabic.

## Features

**Customers**
- Take a ticket by entering a name
- See the number of people ahead and an estimated waiting time
- Get an on-screen message when it is their turn
- Cancel a waiting ticket

**Barber**
- PIN-protected dashboard
- Call the next customer with one button
- Add walk-in customers who have no phone
- Show a QR code that opens the customer page

## Built with

- Python and Flask
- SQLite
- HTML (Jinja templates) and CSS

## Project structure

```
Chair-Ready/
├── app.py              # Routes and queue logic
├── requirements.txt    # Dependencies
├── static/style.css    # Styling
└── templates/          # HTML pages
```

## Run locally

Requires Python 3.10 or newer. Commands for Windows PowerShell:

```powershell
git clone https://github.com/ab2-llah/Chair-Ready.git
cd Chair-Ready
python -m pip install -r requirements.txt
$env:BARBER_PIN="change-this-pin"
python app.py
```

- Customer page: `http://127.0.0.1:5000`
- Barber page: `http://127.0.0.1:5000/barber`

To test from a phone, connect it to the same Wi-Fi and open `http://<computer-ip>:5000`.

## Configuration

| Variable | Required | Description |
|---|---|---|
| `BARBER_PIN` | Yes | PIN for the barber dashboard |
| `SECRET_KEY` | No | Flask session key. A random one is generated at each start if not set |

The average haircut duration (20 minutes) can be changed with `MINUTES` in `app.py`.

## Current limitations

This is a prototype tested locally. It supports one shop with one chair, and it needs stronger security (login protection, CSRF tokens) and a production server before real use.

## Planned improvements

- Multiple barbers
- Better notifications
- Online deployment
