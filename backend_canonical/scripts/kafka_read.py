import os
from confluent_kafka import Consumer
from dotenv import load_dotenv

load_dotenv()

TOPIC = "topic-legacy-fibo.mapping-events"

consumer = Consumer({
    "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
    "security.protocol": "SASL_SSL",
    "sasl.mechanism": "SCRAM-SHA-256",
    "sasl.username": os.environ["KAFKA_SASL_USERNAME"],
    "sasl.password": os.environ["KAFKA_SASL_PASSWORD"],
    "ssl.ca.location": os.environ["KAFKA_CA_PATH"],
    "group.id": "learning-1",
    "auto.offset.reset": "earliest",
})

consumer.subscribe([TOPIC])

try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print("ERROR:", msg.error())
            continue
        print(f"partition={msg.partition()} offset={msg.offset()} "
              f"key={msg.key().decode()} value={msg.value().decode()}")
except KeyboardInterrupt:
    pass
finally:
    consumer.close()