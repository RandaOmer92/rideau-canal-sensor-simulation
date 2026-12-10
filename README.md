# Rideau Canal Skateway - Sensor Simulation

## 1. Overview

This repository contains the IoT sensor simulation for the Rideau Canal Skateway Real-Time Ice Monitoring System.

The Python application simulates three sensors at different locations along the Rideau Canal:

- Dow's Lake
- Fifth Avenue
- NAC

Each sensor collects simulated ice and weather readings and sends them to Azure IoT Hub in JSON format every 10 seconds.

The sensor values change gradually within configured ranges to simulate changing ice and weather conditions.

### Technologies Used

- Python
- Azure IoT Device SDK (`azure-iot-device`)
- `python-dotenv` for loading environment variables
- Azure IoT Hub
- JSON

---

## 2. Prerequisites

Before running the simulator, make sure you have the following:

- Python 3.10 or later
- Git
- An Azure IoT Hub
- Three registered IoT devices: `dows-lake`, `fifth-avenue`, and `nac`
- The primary connection string for each device

---

## 3. Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/RandaOmer92/rideau-canal-sensor-simulation.git
cd rideau-canal-sensor-simulation
```

### Step 2: Install the Required Packages

```bash
python -m pip install -r requirements.txt
```

This installs the Python packages required to run the simulator.

---

## 4. Configuration

### Device Connection Strings

Each simulated sensor needs its own connection string to connect to Azure IoT Hub.

1. Copy the `.env.example` file and rename the copy to `.env`.
2. Open Azure IoT Hub in the Azure Portal.
3. Go to **Devices** and select each registered device.
4. Copy the **Primary connection string** for each device.
5. Add the connection strings to the `.env` file as shown below:

```env
DOWS_LAKE_CONNECTION_STRING=HostName=<your-hub>.azure-devices.net;DeviceId=dows-lake;SharedAccessKey=<key>
FIFTH_AVENUE_CONNECTION_STRING=HostName=<your-hub>.azure-devices.net;DeviceId=fifth-avenue;SharedAccessKey=<key>
NAC_CONNECTION_STRING=HostName=<your-hub>.azure-devices.net;DeviceId=nac;SharedAccessKey=<key>
```

**Note:** The `.env` file contains sensitive information. It is included in `.gitignore` to prevent it from being committed to GitHub.

### Sensor Settings

The `config/sensor_config.json` file contains the settings for the simulated sensors.

| Setting | Description |
|---|---|
| `intervalSeconds` | How often the sensors send readings (10 seconds). |
| `deviceId` | The registered device ID in Azure IoT Hub. |
| `connectionStringEnv` | The environment variable containing the device connection string. |
| `start` | The starting values of the sensor measurements. |
| `ranges` | The minimum and maximum allowed values for each measurement. |

The starting values and ranges are different for each location to simulate different ice and weather conditions along the canal.

The following is an example of the configuration for Dow's Lake:

```json
"Dow's Lake": {
  "deviceId": "dows-lake",
  "connectionStringEnv": "DOWS_LAKE_CONNECTION_STRING",
  "start": {
    "iceThicknessCm": 34,
    "surfaceTemperatureC": -6,
    "snowAccumulationCm": 4,
    "externalTemperatureC": -12
  },
  "ranges": {
    "iceThicknessCm": [28, 40],
    "surfaceTemperatureC": [-10, -1],
    "snowAccumulationCm": [0, 12],
    "externalTemperatureC": [-20, -4]
  }
}
```

The sensor readings change gradually while staying within the configured ranges.

---

## 5. Usage

### Start the Simulator

Run the following command from the project folder:

```bash
python sensor_simulator.py
```

The simulator connects the three devices to Azure IoT Hub. Once connected, each device sends a reading every 10 seconds.

The readings are also displayed in the terminal so they can be monitored while the simulator is running.

Example terminal output:

```text
[Dow's Lake] connected to IoT Hub
[Fifth Avenue] connected to IoT Hub
[NAC] connected to IoT Hub
Sending one reading per device every 10 seconds. Press Ctrl+C to stop.
[Dow's Lake] sent {"location": "Dow's Lake", "iceThicknessCm": 33.82, ...}
```

### Stop the Simulator

Press **Ctrl+C** in the terminal to stop the simulator.

The application closes the device connections before exiting.

---

## 6. Code Structure

### Project Files

```text
rideau-canal-sensor-simulation/
|__ sensor_simulator.py
|__ requirements.txt
|__ .env.example
|__ .gitignore
|__ config/
   |__ sensor_config.json
```

| File | Purpose |
|---|---|
| `sensor_simulator.py` | Contains the main sensor simulation code. |
| `requirements.txt` | Lists the required Python packages. |
| `.env.example` | Provides a template for the device connection strings. |
| `.gitignore` | Prevents sensitive files and Python cache files from being committed to GitHub. |
| `config/sensor_config.json` | Contains the sensor settings, starting values, and measurement ranges. |

### Main Components of sensor_simulator.py

#### load_config()

Reads the sensor settings from the `config/sensor_config.json` file.

#### SkatewaySensor Class

Represents a simulated sensor at one location and keeps track of its current measurements.

The class contains the following methods:

- `_step()` - Changes a measurement by a small random amount while keeping it within its configured range.
- `read()` - Creates a sensor reading containing the location, four measurements, and a UTC timestamp.

#### main()

This is the main function that runs the simulator.

It performs the following tasks:

1. Loads the environment variables from the `.env` file.
2. Loads the sensor configuration.
3. Creates an IoT Hub client for each device.
4. Connects the three devices to Azure IoT Hub.
5. Generates a reading for each location.
6. Converts each reading into valid JSON using `json.dumps()`.
7. Sets the message content type to `application/json` and the encoding to `utf-8`.
8. Sends the readings to Azure IoT Hub every 10 seconds.
9. Closes the device connections when the simulator is stopped.

---

## 7. Sensor Data Format

Each sensor sends its readings to Azure IoT Hub in JSON format.

### Data Fields

| Field | Data Type | Description |
|---|---|---|
| `location` | String | The sensor location: Dow's Lake, Fifth Avenue, or NAC. |
| `iceThicknessCm` | Number | Ice thickness in centimetres. |
| `surfaceTemperatureC` | Number | Ice surface temperature in degrees Celsius. |
| `snowAccumulationCm` | Number | Snow accumulation in centimetres. |
| `externalTemperatureC` | Number | Outside air temperature in degrees Celsius. |
| `timestamp` | String | The date and time of the reading in UTC (ISO 8601 format). |

### Example JSON Message

```json
{
  "location": "Dow's Lake",
  "iceThicknessCm": 33.82,
  "surfaceTemperatureC": -5.91,
  "snowAccumulationCm": 4.12,
  "externalTemperatureC": -12.47,
  "timestamp": "2026-12-10T00:46:20+00:00"
}
```

Azure IoT Hub receives these messages and makes them available to Azure Stream Analytics for processing.

---

## 8. Troubleshooting

The following table lists some common problems that may occur when running the simulator and how to solve them.

| Problem | Solution |
|---|---|
| Missing connection string error | Make sure the `.env` file exists in the project folder and contains all three device connection strings. |
| `ModuleNotFoundError: No module named 'azure'` | Run `python -m pip install -r requirements.txt` to install the required packages. |
| The simulator cannot connect to Azure IoT Hub | Check that the connection strings are correct and that all three devices are enabled in IoT Hub. |
| No messages appear in Azure IoT Hub | Make sure the simulator is running. Check the message count on the IoT Hub Overview page. |
| Messages stop after several hours | Check the IoT Hub daily message limit. The Free tier allows 8,000 messages per day. |
| Changes to the sensor configuration are not applied | Stop the simulator using Ctrl+C and restart it after saving the configuration file. |

### IoT Hub Message Limit

Each sensor sends one message every 10 seconds.

With three sensors, the simulator sends:

- 18 messages per minute
- 1,080 messages per hour
- 25,920 messages in 24 hours

The Azure IoT Hub Free tier allows 8,000 messages per day. This means the simulator can run for approximately 7 hours per day before reaching the daily limit, assuming no other messages use the quota.

---