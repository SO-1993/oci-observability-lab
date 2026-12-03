"""Tiny ticket-booking API that writes one JSON line per business event."""
import datetime, json, os, random, time, uuid
from flask import Flask, jsonify, request

LOG_FILE = os.environ.get("EVENT_LOG", "/var/log/tickets/events.log")
app = Flask(__name__)


def emit(event, session, **extra):
    """Append one business event as a JSON line."""
    record = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "event": event, "session": session, **extra}
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(record) + "\n")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/shows")
def shows():
    session = request.args.get("session", str(uuid.uuid4())[:8])
    emit("show_viewed", session)
    return jsonify(session=session, shows=["Comedy Night", "Jazz Live", "Indie Gig"])


@app.post("/seats")
def seats():
    data = request.get_json(force=True)
    emit("seat_selected", data["session"], price=data.get("price", 0))
    return {"ok": True}


@app.post("/checkout")
def checkout():
    data = request.get_json(force=True)
    price = data.get("price", 0)
    start = time.time()
    emit("checkout_started", data["session"], price=price)
    time.sleep(random.uniform(0.05, 0.4))  # pretend to call a payment provider
    latency = round((time.time() - start) * 1000)
    if random.random() < 0.05:
        emit("payment_failed", data["session"], price=price, latency_ms=latency)
        return {"ok": False, "error": "payment declined"}, 402
    emit("ticket_purchased", data["session"], price=price, latency_ms=latency)
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8080)))