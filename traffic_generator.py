"""
traffic_generator.py
Simulateur de trafic réseau réaliste pour le dashboard d'analyse.

Génère des événements réseau plausibles (requêtes HTTP, connexions TCP)
avec une distribution réaliste : IPs variées, types de requêtes pondérés,
pics d'activité périodiques pour simuler un trafic réel.
"""

import random
import time
import uuid
from datetime import datetime, timezone


# Pool d'IPs sources simulant des clients variés (mélange interne/externe)
SOURCE_IP_POOL = [
    "192.168.1.{}".format(i) for i in range(10, 60)
] + [
    "10.0.0.{}".format(i) for i in range(1, 30)
] + [
    "203.0.113.{}".format(i) for i in range(1, 20)  # plage publique de test (RFC 5737)
]

# Types d'événements réseau avec poids réalistes
EVENT_TYPES = [
    ("HTTP_GET", 45),
    ("HTTP_POST", 20),
    ("TCP_CONNECT", 15),
    ("DNS_QUERY", 12),
    ("HTTP_ERROR_4XX", 5),
    ("HTTP_ERROR_5XX", 2),
    ("SUSPICIOUS_SCAN", 1),
]

PORTS = [80, 443, 8080, 22, 53, 3306, 5432]


def _weighted_choice(items_with_weights):
    items, weights = zip(*items_with_weights)
    return random.choices(items, weights=weights, k=1)[0]


def generate_event() -> dict:
    """Génère un événement réseau simulé unique."""
    event_type = _weighted_choice(EVENT_TYPES)
    source_ip = random.choice(SOURCE_IP_POOL)
    port = random.choice(PORTS)
    payload_size = random.randint(64, 8192)

    return {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source_ip": source_ip,
        "event_type": event_type,
        "port": port,
        "payload_size": payload_size,
        "is_anomaly": event_type == "SUSPICIOUS_SCAN",
    }


def generate_burst(min_events: int = 1, max_events: int = 5) -> list[dict]:
    """
    Génère un lot d'événements, avec une probabilité de pic d'activité
    (simulateur de rafales de trafic, comme un vrai réseau).
    """
    is_burst = random.random() < 0.1  # 10% de chance de pic
    count = random.randint(8, 15) if is_burst else random.randint(min_events, max_events)
    return [generate_event() for _ in range(count)]


if __name__ == "__main__":
    # Test rapide en standalone
    for event in generate_burst():
        print(event)
        time.sleep(0.05)
