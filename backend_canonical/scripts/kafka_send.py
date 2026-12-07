import os
from confluent_kafka import Producer
from dotenv import load_dotenv

load_dotenv()

TOPIC = "topic-legacy-fibo.mapping-events"

producer = Producer({
    "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
    "security.protocol": "SASL_SSL",
    "sasl.mechanism": "SCRAM-SHA-256",
    "sasl.username": os.environ["KAFKA_SASL_USERNAME"],
    "sasl.password": os.environ["KAFKA_SASL_PASSWORD"],
    "ssl.ca.location": os.environ["KAFKA_CA_PATH"],
})


def on_delivery(err, msg):
    if err:
        print("FAILED:", err)
    else:
        print(f"OK: partition={msg.partition()} offset={msg.offset()}")


producer.produce(TOPIC, key="45", value='{"hello": "kafka"}', on_delivery=on_delivery)
producer.flush(10)