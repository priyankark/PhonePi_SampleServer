import os
import socket

from flask import Flask
from flask_sock import Sock

PORT = int(os.environ.get("PORT", 5000))
SENSORS = [
    "accelerometer",
    "gyroscope",
    "magnetometer",
    "orientation",
    "stepcounter",
    "thermometer",
    "lightsensor",
    "proximity",
    "geolocation",
]


def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # doesn't even have to be reachable
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def print_instructions():
    address = get_ip()
    print("Your Computer Name is: " + socket.gethostname())
    print("Your Computer IP Address is: " + address)
    print("Enter {0}:{1} in the app [PhonePi] and select the sensors to stream. For PhonePi+ just enter {0}, without the port".format(address, PORT))


app = Flask(__name__)
# The apps connect to either "/sensor" or "//sensor".
app.url_map.merge_slashes = False
app.config["SOCK_SERVER_OPTIONS"] = {"max_message_size": 1024 * 1024}
sock = Sock(app)


def stream(sensor):
    def handler(ws):
        with open(sensor + ".txt", "a") as f:
            while True:
                message = ws.receive()
                print(message)
                ws.send(message)
                print(message, file=f, flush=True)
    handler.__name__ = sensor
    return handler


for name in SENSORS:
    handler = stream(name)
    sock.route("/" + name)(handler)
    sock.route("//" + name, endpoint=name + "_double_slash")(handler)


@app.route("/")
def hello():
    return "Hello World!"


if __name__ == "__main__":
    print_instructions()
    app.run(host="0.0.0.0", port=PORT)
