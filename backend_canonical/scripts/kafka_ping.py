import os
from confluent_kafka.admin import AdminClient
from dotenv import load_dotenv

load_dotenv()

admin = AdminClient({
    "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
    "security.protocol": "SASL_SSL",
    "sasl.mechanism": "SCRAM-SHA-256",
    "sasl.username": os.environ["KAFKA_SASL_USERNAME"],
    "sasl.password": os.environ["KAFKA_SASL_PASSWORD"],
    "ssl.ca.location": os.environ["KAFKA_CA_PATH"],
})

metadata = admin.list_topics(timeout=10)
for name, topic in metadata.topics.items():
    print(name, "-", len(topic.partitions), "partitions")