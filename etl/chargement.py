import os

import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# Lire les paramètres de connexion depuis le fichier .env
load_dotenv()


def connecter():
    """Ouvre une connexion à PostgreSQL."""
    return psycopg2.connect(
        host=os.getenv("DB_HOTE"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NOM"),
        user=os.getenv("DB_UTILISATEUR"),
        password=os.getenv("DB_MOT_DE_PASSE"),
    )


def vider_tables(conn):
    """Vide les tables pour pouvoir relancer l'ETL sans doublons."""
    curseur = conn.cursor()
    curseur.execute("TRUNCATE evaluation, historique_credit, client, sanction RESTART IDENTITY")
    curseur.close()


def charger_table(conn, table, df):
    """Insère toutes les lignes d'un DataFrame dans une table."""
    # NaN (pandas) -> None (NULL en SQL)
    df = df.astype(object).where(df.notna(), None)
    lignes = list(df.itertuples(index=False, name=None))

    colonnes = ", ".join(df.columns)
    requete = f"INSERT INTO {table} ({colonnes}) VALUES %s"

    curseur = conn.cursor()
    execute_values(curseur, requete, lignes, page_size=5000)
    curseur.close()
    print(f"{table} : {len(lignes)} lignes insérées")
