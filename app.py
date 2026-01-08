from flask import Flask, render_template, jsonify, request
import threading
import time

app = Flask(__name__)

TOTAL_FLOORS = 11  # T + 10

class Elevator:
    def __init__(self):
        self.current_floor = 0
        self.state = "idle"      # idle, moving, loading, unloading
        self.direction = None   # up, down

        self.destinations = set()
        self.external_up = set()
        self.external_down = set()

        self.visual_position = 0

    def has_pending(self):
        return self.destinations or self.external_up or self.external_down

    def next_up(self):
        ups = [f for f in self.destinations | self.external_up if f > self.current_floor]
        return min(ups) if ups else None

    def next_down(self):
        downs = [f for f in self.destinations | self.external_down if f < self.current_floor]
        return max(downs) if downs else None

    def step(self):
        # ===== IDLE =====
        if self.state == "idle":
            # Caso especial: Térreo só sobe
            if self.current_floor == 0 and self.external_up:
                self.external_up.discard(0)
                self.state = "loading"
                self.direction = "up"
                return

            if not self.has_pending():
                return

            if self.next_up() is not None:
                self.direction = "up"
            elif self.current_floor > 0 and self.next_down() is not None:
                self.direction = "down"
            else:
                return

            self.state = "moving"

        # ===== MOVING =====
        elif self.state == "moving":
            time.sleep(2)

            if self.direction == "up":
                self.current_floor += 1
            elif self.direction == "down" and self.current_floor > 0:
                self.current_floor -= 1

            self.current_floor = max(0, min(self.current_floor, TOTAL_FLOORS - 1))
            self.visual_position = (self.current_floor / (TOTAL_FLOORS - 1)) * 100

            # Destino interno
            if self.current_floor in self.destinations:
                self.destinations.remove(self.current_floor)
                self.state = "unloading"
                return

            # Chamada externa
            if self.direction == "up" and self.current_floor in self.external_up:
                self.external_up.remove(self.current_floor)
                self.state = "loading"
                return

            if self.direction == "down" and self.current_floor in self.external_down:
                self.external_down.remove(self.current_floor)
                self.state = "loading"
                return

            # Continua ou para
            if self.direction == "up" and self.next_up() is None:
                if self.current_floor > 0 and self.next_down() is not None:
                    self.direction = "down"
                else:
                    self.state = "idle"

            if self.direction == "down" and self.next_down() is None:
                self.state = "idle"

        # ===== LOADING =====
        elif self.state == "loading":
            pass

        # ===== UNLOADING =====
        elif self.state == "unloading":
            time.sleep(3)
            self.state = "idle"
            self.direction = None


elevator = Elevator()

def loop():
    while True:
        time.sleep(0.1)
        elevator.step()

threading.Thread(target=loop, daemon=True).start()

@app.route("/")
def dashboard():
    floors = list(range(TOTAL_FLOORS - 1, -1, -1))
    return render_template("dashboard.html", floors=floors)

@app.route("/state")
def state():
    return jsonify({
        "floor": elevator.current_floor,
        "display": "T" if elevator.current_floor == 0 else elevator.current_floor,
        "state": elevator.state,
        "direction": elevator.direction,
        "position": elevator.visual_position
    })

@app.route("/call", methods=["POST"])
def call():
    data = request.json
    floor = data["floor"]
    direction = data["direction"]

    if floor == 0 and direction == "up":
        elevator.external_up.add(0)
        return jsonify(success=True)

    if direction == "up" and floor < TOTAL_FLOORS - 1:
        elevator.external_up.add(floor)

    if direction == "down" and floor > 0:
        elevator.external_down.add(floor)

    return jsonify(success=True)

@app.route("/destination", methods=["POST"])
def destination():
    floor = request.json["floor"]

    if floor > elevator.current_floor:
        elevator.destinations.add(floor)

    if elevator.state == "loading":
        elevator.state = "moving"

    return jsonify(success=True)

if __name__ == "__main__":
    app.run(debug=True)
