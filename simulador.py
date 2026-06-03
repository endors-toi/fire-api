import requests
import time
import random

while True:

    data = {
        "service_id": "arduino_01",
        "sensor_1": round(random.uniform(20, 90), 1),
        "sensor_2": round(random.uniform(20, 90), 1),
        "sensor_3": round(random.uniform(20, 90), 1)
    }

    response = requests.post(
        "http://localhost:8000/readings/batch",
        json=data
    )

    print("Datos enviados:", data)
    print("Respuesta API:", response.json())

    # 60 segundos = 1 minuto
    time.sleep(10)