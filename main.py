from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timezone

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

THRESHOLD_WARNING = 30
THRESHOLD_DANGER = 70

SENSOR_NAMES = {
    "sensor-1": "Sensor 1",
    "sensor-2": "Sensor 2",
    "sensor-3": "Sensor 3",
}

readings_history = []

sensors = {
    sensor_id: {
        "id": sensor_id,
        "name": name,
        "temperature": 0.0,
        "state": "O",
        "last_updated": None,
    }
    for sensor_id, name in SENSOR_NAMES.items()
}


def classify(temperature: float) -> str:
    if temperature >= THRESHOLD_DANGER:
        return "D"
    if temperature >= THRESHOLD_WARNING:
        return "W"
    return "O"


def record_sensor(sensor_id: str, temperature: float) -> None:
    if sensor_id not in sensors:
        sensors[sensor_id] = {
            "id": sensor_id,
            "name": sensor_id,
            "temperature": 0.0,
            "state": "O",
            "last_updated": None,
        }
    sensors[sensor_id]["temperature"] = temperature
    sensors[sensor_id]["state"] = classify(temperature)
    sensors[sensor_id]["last_updated"] = datetime.now(timezone.utc).isoformat()


class SensorReading(BaseModel):
    sensor_id: str
    temperature: float


class BatchReading(BaseModel):
    service_id: str
    sensor_1: float
    sensor_2: float
    sensor_3: float


@app.post("/readings")
def receive_reading(reading: SensorReading):
    record_sensor(reading.sensor_id, reading.temperature)

    registro = {
        "sensor_id": reading.sensor_id,
        "temperature": reading.temperature,
        "state": sensors[reading.sensor_id]["state"],
        "received_at": datetime.now(timezone.utc).isoformat(),
    }
    readings_history.append(registro)

    return {"status": "ok", "state": registro["state"]}


@app.post("/readings/batch")
def receive_batch(reading: BatchReading):
    values = {
        "sensor-1": reading.sensor_1,
        "sensor-2": reading.sensor_2,
        "sensor-3": reading.sensor_3,
    }
    for sensor_id, temperature in values.items():
        record_sensor(sensor_id, temperature)

    alerta = any(v >= THRESHOLD_DANGER for v in values.values())

    registro = {
        "service_id": reading.service_id,
        "sensor_1": reading.sensor_1,
        "sensor_2": reading.sensor_2,
        "sensor_3": reading.sensor_3,
        "alerta_incendio": alerta,
        "received_at": datetime.now(timezone.utc).isoformat(),
    }
    readings_history.append(registro)

    return {"status": "ok", "alerta_incendio": alerta}


@app.get("/status")
def get_status():
    return {"sensors": list(sensors.values())}


@app.get("/readings")
def get_all():
    return readings_history
