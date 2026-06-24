"""
supabase_client.py
Initialise et expose le client Supabase utilisé par l'application Flask.

Les credentials sont lus depuis les variables d'environnement (.env),
jamais codés en dur — bonne pratique de sécurité de base.
"""

import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

_client: Client | None = None


def get_client() -> Client:
    """Retourne une instance unique (singleton) du client Supabase."""
    global _client
    if _client is None:
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise RuntimeError(
                "SUPABASE_URL et SUPABASE_KEY doivent être définis dans .env. "
                "Copiez .env.example vers .env et renseignez vos credentials."
            )
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


TABLE_NAME = "network_events"

# SQL à exécuter dans l'éditeur SQL de Supabase pour créer la table :
CREATE_TABLE_SQL = """
create table if not exists network_events (
    id uuid primary key,
    timestamp timestamptz not null,
    source_ip text not null,
    event_type text not null,
    port integer not null,
    payload_size integer not null,
    is_anomaly boolean default false,
    created_at timestamptz default now()
);

create index if not exists idx_network_events_timestamp
    on network_events (timestamp desc);

create index if not exists idx_network_events_type
    on network_events (event_type);
"""
