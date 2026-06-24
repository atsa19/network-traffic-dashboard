"""
app.py
Application Flask — Dashboard d'Analyse de Trafic Réseau Temps Réel.

Architecture :
    traffic_generator -> Supabase (stockage) -> API Flask -> Chart.js (frontend)

Un thread d'arrière-plan génère du trafic simulé en continu et l'insère
dans Supabase. Le frontend interroge l'API toutes les 3 secondes (polling)
pour rafraîchir les graphiques.
"""

import threading
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, render_template

from supabase_client import get_client, TABLE_NAME
from traffic_generator import generate_burst

app = Flask(__name__)

# Intervalle entre deux injections de trafic simulé (secondes)
INGESTION_INTERVAL = 4


def ingestion_loop():
    """
    Thread d'arrière-plan : génère et insère du trafic simulé en continu.
    Tourne indépendamment des requêtes HTTP reçues par Flask.
    """
    client = get_client()
    while True:
        try:
            events = generate_burst()
            if events:
                client.table(TABLE_NAME).insert(events).execute()
                print(f"[ingestion] {len(events)} événement(s) inséré(s)")
        except Exception as exc:
            print(f"[ingestion] erreur : {exc}")
        time.sleep(INGESTION_INTERVAL)


@app.route("/")
def index():
    """Page principale du dashboard."""
    return render_template("index.html")


@app.route("/api/events/recent")
def recent_events():
    """Retourne les 50 derniers événements réseau capturés."""
    client = get_client()
    result = (
        client.table(TABLE_NAME)
        .select("*")
        .order("timestamp", desc=True)
        .limit(50)
        .execute()
    )
    return jsonify(result.data)


@app.route("/api/stats/summary")
def stats_summary():
    """
    Calcule des statistiques agrégées sur les 5 dernières minutes :
    - nombre total d'événements
    - répartition par type d'événement
    - nombre d'anomalies détectées
    - débit moyen (événements / minute)
    """
    client = get_client()
    five_min_ago = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()

    result = (
        client.table(TABLE_NAME)
        .select("*")
        .gte("timestamp", five_min_ago)
        .execute()
    )
    events = result.data

    type_counts = Counter(e["event_type"] for e in events)
    anomaly_count = sum(1 for e in events if e.get("is_anomaly"))
    total = len(events)

    return jsonify({
        "total_events": total,
        "anomaly_count": anomaly_count,
        "events_per_minute": round(total / 5, 1) if total else 0,
        "by_type": dict(type_counts),
        "window_minutes": 5,
    })


@app.route("/api/stats/timeline")
def stats_timeline():
    """
    Retourne le nombre d'événements par tranche de 30 secondes
    sur les 5 dernières minutes — alimente le graphique temps réel.
    """
    client = get_client()
    ten_min_ago = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()

    result = (
        client.table(TABLE_NAME)
        .select("timestamp")
        .gte("timestamp", ten_min_ago)
        .order("timestamp")
        .execute()
    )

    buckets: dict[str, int] = {}
    for e in result.data:
        ts = datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))
        bucket_key = ts.strftime("%H:%M:%S")[:7] + "0"  # arrondi à 30s
        buckets[bucket_key] = buckets.get(bucket_key, 0) + 1

    labels = sorted(buckets.keys())
    values = [buckets[k] for k in labels]

    return jsonify({"labels": labels, "values": values})


if __name__ == "__main__":
    ingestion_thread = threading.Thread(target=ingestion_loop, daemon=True)
    ingestion_thread.start()
    app.run(debug=True, host="0.0.0.0", port=5000)
