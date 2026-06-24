# Dashboard d'Analyse de Trafic Réseau Temps Réel

Pipeline de capture de données et interface de data visualization pour analyser des patterns de trafic réseau en temps réel.

## Aperçu

![Vue d'ensemble du dashboard](screenshots/dashboard-overview.png)

*474 événements capturés en 5 minutes, débit de 94.8 événements/min, 2 anomalies détectées automatiquement (SUSPICIOUS_SCAN), répartition par type de trafic.*

![Table des événements en temps réel](screenshots/events-table.png)

*Flux des derniers événements réseau capturés avec IP source, type, port et taille de payload.*

## Architecture


```
Générateur de trafic simulé (Python)
        │
        ▼
   Supabase (PostgreSQL managé, BaaS)
        │
        ▼
   API Flask (3 endpoints REST)
        │
        ▼
   Frontend Chart.js (polling 3s)
```

## Stack technique

- **Backend** : Python, Flask
- **Base de données** : Supabase (PostgreSQL as a Service)
- **Frontend** : HTML/CSS/JS vanilla, Chart.js
- **Ingestion** : thread Python en arrière-plan, génération continue d'événements

## Fonctionnalités

- Génération de trafic réseau simulé réaliste (IPs, types de requêtes pondérés, pics d'activité)
- Stockage cloud via Supabase avec indexation sur timestamp et type d'événement
- 3 endpoints API : événements récents, résumé statistique, timeline temporelle
- Dashboard temps réel : KPIs, graphique de volume, répartition par type, table des événements
- Détection et mise en évidence visuelle des anomalies (scan suspect)

## Installation

```bash
git clone <repo>
cd network-traffic-dashboard
pip install -r requirements.txt
```

### Configuration Supabase

1. Créer un projet sur [supabase.com](https://supabase.com) (gratuit)
2. Dans l'éditeur SQL Supabase, exécuter le script de `supabase_client.py` (variable `CREATE_TABLE_SQL`)
3. Copier `.env.example` vers `.env` et renseigner `SUPABASE_URL` et `SUPABASE_KEY` (Project Settings > API)

### Lancement

```bash
python app.py
```

Le dashboard est accessible sur `http://localhost:5000`.

## Endpoints API

| Endpoint | Description |
|----------|-------------|
| `GET /api/events/recent` | 50 derniers événements réseau |
| `GET /api/stats/summary` | Statistiques agrégées sur 5 minutes (total, anomalies, débit) |
| `GET /api/stats/timeline` | Volume d'événements par tranche de 30s |

## Choix techniques

- **Supabase plutôt que SQLite** : démontre la capacité à travailler avec un BaaS cloud managé, plus proche des standards d'entreprise qu'une base fichier locale.
- **Thread d'ingestion séparé** : simule un flux de données continu indépendant des requêtes HTTP, pattern réaliste pour un pipeline de collecte.
- **Polling plutôt que WebSocket** : choix volontaire de simplicité pour un POC — évolution possible vers Supabase Realtime en V2.
