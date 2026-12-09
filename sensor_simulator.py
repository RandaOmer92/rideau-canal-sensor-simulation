"""Simulate Rideau Canal Skateway sensors and send their readings to Azure IoT Hub.

Three simulated devices (Dow's Lake, Fifth Avenue, NAC) each send one JSON
reading every 10 seconds. Each reading contains ice thickness, surface
temperature, snow accumulation, and external temperature, plus the location
and a UTC timestamp.

Usage:
    python sensor_simulator.py      # needs a .env file (see .env.example)
    Press Ctrl+C to stop.
"""

import json
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

from azure.iot.device import IoTHubDeviceClient, Message
from dotenv import load_dotenv

CONFIG_PATH = Path(__file__).parent / "config" / "sensor_config.json"


def load_config():
    """Read the sensor settings (locations, value ranges, interval)."""
    with open(CONFIG_PATH, encoding="utf-8") as file:
        return json.load(file)


class SkatewaySensor:
    """One simulated sensor station at a single location.

    Values change gradually (a small random step each time, kept inside a
    range) instead of jumping to a new random number, so the dashboard charts
    look realistic.
    """

    def __init__(self, location, settings):
        self.location = location
        self.ranges = settings["ranges"]
        # Start each value at the location's own baseline.
        self.state = dict(settings["start"])

    def _step(self, name, max_change):
        low, high = self.ranges[name]
        value = self.state[name] + random.uniform(-max_change, max_change)
        self.state[name] = min(high, max(low, value))  # keep inside the range
        return round(self.state[name], 2)

    def read(self):
        """Return one reading as a dictionary ready to send as JSON."""
        return {
            "location": self.location,
            "iceThicknessCm": self._step("iceThicknessCm", 0.6),
            "surfaceTemperatureC": self._step("surfaceTemperatureC", 0.4),
            "snowAccumulationCm": self._step("snowAccumulationCm", 0.3),
            "externalTemperatureC": self._step("externalTemperatureC", 0.5),
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }


def main():
    load_dotenv()  # reads the .env file in this folder
    config = load_config()
    interval = config.get("intervalSeconds", 10)
    devices = []  # one (location, sensor, client) entry per device

    try:
        # Connect each device with its own connection string from IoT Hub.
        for location, settings in config["locations"].items():
            connection_string = os.getenv(settings["connectionStringEnv"], "").strip()
            if not connection_string:
                raise SystemExit(f"Missing {settings['connectionStringEnv']} in .env "
                                 f"(device for {location}). See .env.example.")
            client = IoTHubDeviceClient.create_from_connection_string(connection_string)
            client.connect()
            devices.append((location, SkatewaySensor(location, settings), client))
            print(f"[{location}] connected to IoT Hub")

        print(f"Sending one reading per device every {interval} seconds. Press Ctrl+C to stop.")
        while True:
            for location, sensor, client in devices:
                reading = sensor.read()
                message = Message(json.dumps(reading))
                # Mark the message as JSON so Stream Analytics can read each field.
                message.content_type = "application/json"
                message.content_encoding = "utf-8"
                client.send_message(message)
                print(f"[{location}] sent {json.dumps(reading)}")
            time.sleep(interval)

    except KeyboardInterrupt:
        print("Stopping the simulator...")
    finally:
        # Close every connection that was opened.
        for location, _, client in devices:
            client.shutdown()
            print(f"[{location}] disconnected")


if __name__ == "__main__":
    main()
