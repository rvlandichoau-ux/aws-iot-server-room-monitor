"""Simulated server room sensor that publishes readings to AWS IoT Core over MQTT with mutual TLS.

Configuration comes from environment variables, so no endpoint or key is stored in the code.
"""
import json
import os
import random
import time

from awscrt import mqtt
from awsiot import mqtt_connection_builder

ENDPOINT = os.environ["IOT_ENDPOINT"]            # aws iot describe-endpoint --endpoint-type iot:Data-ATS
PROJECT = os.environ.get("PROJECT_NAME", "serverroom-monitor")
CERT_DIR = os.environ.get("CERT_DIR", "certs")   # kept out of git, see .gitignore
COUNT = int(os.environ.get("READINGS", "20"))
INTERVAL = float(os.environ.get("INTERVAL_SECS", "5"))

CLIENT_ID = f"{PROJECT}-sensor-01"
TOPIC = f"{PROJECT}/sensor-01/data"


def reading(step: int) -> dict:
    """Mostly normal values, with a slow temperature climb late in the run to trip the alert rule."""
    temp = random.uniform(20.0, 25.0)
    if step > COUNT * 0.7:
        temp += (step - COUNT * 0.7) * 1.2
    return {
        "sensorId": "sensor-01",
        "temperature": round(temp, 1),
        "humidity": round(random.uniform(35.0, 55.0), 1),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def main() -> None:
    conn = mqtt_connection_builder.mtls_from_path(
        endpoint=ENDPOINT,
        cert_filepath=os.path.join(CERT_DIR, "device.pem.crt"),
        pri_key_filepath=os.path.join(CERT_DIR, "private.pem.key"),
        ca_filepath=os.path.join(CERT_DIR, "AmazonRootCA1.pem"),
        client_id=CLIENT_ID,
        clean_session=True,
        keep_alive_secs=30,
    )
    conn.connect().result()
    print(f"Connected as {CLIENT_ID}")
    try:
        for i in range(1, COUNT + 1):
            data = reading(i)
            conn.publish(topic=TOPIC, payload=json.dumps(data), qos=mqtt.QoS.AT_LEAST_ONCE)
            print(f"[{i}/{COUNT}] {data}")
            time.sleep(INTERVAL)
    finally:
        conn.disconnect().result()
        print("Disconnected")


if __name__ == "__main__":
    main()
