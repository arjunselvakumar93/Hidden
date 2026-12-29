import os

KAFKA = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
DATABASE = os.getenv(
    "DATABASE_URL", "postgresql://hidden:hidden-local@localhost:5432/hidden"
)
ORTHANC = os.getenv("ORTHANC_URL", "http://localhost:8042")
ORTHANC_AUTH = (
    os.getenv("ORTHANC_USER", "hidden"),
    os.getenv("ORTHANC_PASSWORD", "hidden-local"),
)
