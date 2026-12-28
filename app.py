import os, secrets, sqlite3
from datetime import date
from flask import Flask, g, redirect, render_template, request, session, url_for, abort

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
PIN = os.environ.get("BARBER_PIN")
if not PIN:
    raise SystemExit("حدد BARBER_PIN قبل التشغيل")
MINUTES = 20                                 # متوسط مدة الحلاقة
DB = "queue.db"

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB, isolation_level=None)
        g.db.row_factory = sqlite3.Row
        g.db.execute("""CREATE TABLE IF NOT EXISTS tickets(
            id INTEGER PRIMARY KEY, day TEXT, number INTEGER, name TEXT,
            token TEXT UNIQUE, status TEXT DEFAULT 'waiting')""")
    return g.db

@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()

def today():
    return date.today().isoformat()

def add_ticket(name):
    token = secrets.token_urlsafe(8)
    c = db()
    c.execute("BEGIN IMMEDIATE")   # حتى ما ياخذوش زوج نفس الرقم
    n = c.execute("SELECT COALESCE(MAX(number),0)+1 FROM tickets WHERE day=?", (today(),)).fetchone()[0]
    c.execute("INSERT INTO tickets(day,number,name,token) VALUES(?,?,?,?)", (today(), n, name, token))
    c.execute("COMMIT")
    return token

def rows(status):
    return db().execute("SELECT * FROM tickets WHERE day=? AND status=? ORDER BY number", (today(), status)).fetchall()

@app.get("/")
def home():
    mine = db().execute("SELECT token FROM tickets WHERE token=? AND day=? AND status IN ('waiting','serving')",
                        (session.get("token"), today())).fetchone()
    if mine:
        return redirect(url_for("ticket", token=mine["token"]))
    return render_template("home.html", n=len(rows("waiting")), m=MINUTES)

@app.post("/take")
def take():
    name = request.form.get("name", "").strip()[:30]
    if not name:
        return redirect("/")
    session["token"] = add_ticket(name)
    return redirect(url_for("ticket", token=session["token"]))

@app.get("/t/<token>")
def ticket(token):
    t = db().execute("SELECT * FROM tickets WHERE token=? AND day=?", (token, today())).fetchone()
    if not t:
        return redirect("/")
    ahead = sum(r["number"] < t["number"] for r in rows("waiting")) + len(rows("serving"))
    return render_template("ticket.html",
      refresh=t["status"] in ("waiting", "serving"), t=t, ahead=ahead, m=MINUTES)

@app.post("/cancel/<token>")
def cancel(token):
    db().execute("UPDATE tickets SET status='cancelled' WHERE token=? AND status='waiting'", (token,))
    return redirect("/")

@app.route("/barber", methods=["GET", "POST"])
def barber():
    if request.method == "POST" and "pin" in request.form:
        session["barber"] = secrets.compare_digest(request.form["pin"].encode(), PIN.encode())
        return redirect("/barber")
    if not session.get("barber"):
        return render_template("login.html")
    cur, wait = rows("serving"), rows("waiting")
    return render_template("barber.html",
      cur=cur, wait=wait)

def need_barber():
    if not session.get("barber"):
        abort(403)

@app.post("/next")
def next_customer():
    need_barber()
    c = db()
    c.execute("BEGIN IMMEDIATE")
    c.execute("UPDATE tickets SET status='done' WHERE day=? AND status='serving'", (today(),))
    c.execute("""UPDATE tickets SET status='serving' WHERE id=(SELECT id FROM tickets
                 WHERE day=? AND status='waiting' ORDER BY number LIMIT 1)""", (today(),))
    c.execute("COMMIT")
    return redirect("/barber")

@app.post("/add")
def add():
    need_barber()
    name = request.form.get("name", "").strip()[:30]
    if name:
        add_ticket(name)
    return redirect("/barber")

@app.get("/qr")
def qr():
    need_barber()
    import io, qrcode, qrcode.image.svg
    link = request.host_url
    buf = io.BytesIO()
    qrcode.make(link, image_factory=qrcode.image.svg.SvgPathImage, box_size=20).save(buf)
    svg = buf.getvalue().decode().split("?>", 1)[-1]
    return render_template("qr.html", svg=svg, link=link)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
