#!/usr/bin/env python

import asyncio
import os
import socket

from websockets.asyncio.server import serve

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


async def save(websocket):
    # The apps connect to either "/sensor" or "//sensor".
    sensor = websocket.request.path.split("?")[0].lstrip("/")
    if sensor not in SENSORS:
        await websocket.close(1008, "Unknown sensor")
        return
    with open(sensor + ".txt", "a") as f:
        async for message in websocket:
            print(message)
            print(message, file=f, flush=True)


async def main():
    print_instructions()
    async with serve(save, "0.0.0.0", PORT) as server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
