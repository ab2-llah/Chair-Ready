# Chair-Ready

Chair-Ready is a small Arabic queue management app for barbershops. Customers can take a ticket and track their position, while the barber can manage the queue with a PIN.

## Requirements

- Python 3.10 or newer

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set BARBER_PIN=change-this-pin
python app.py
```

Open `http://localhost:5000`. Set `BARBER_PIN` to the PIN the barber will use.

## Environment variables

- `BARBER_PIN`: required PIN for barber controls.
- `SECRET_KEY`: optional Flask session secret. A random secret is generated on each start when it is not set.

SQLite data is stored in `queue.db` and is excluded from Git.
