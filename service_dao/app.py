import os

import psycopg2
from dotenv import load_dotenv
from flask import Flask, jsonify

load_dotenv()

app = Flask(__name__)


def connecter():
    """Ouvre une connexion à PostgreSQL."""
    return psycopg2.connect(
        host=os.getenv("DB_HOTE"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NOM"),
        user=os.getenv("DB_UTILISATEUR"),
        password=os.getenv("DB_MOT_DE_PASSE"),
    )


@app.route("/dao/clients/<int:id_client>", methods=["GET"])
def obtenir_client(id_client):
    con = connecter()
    curseur = con.cursor()
    curseur.execute("SELECT * FROM client WHERE id_client = %s", (id_client,))
    ligne = curseur.fetchone()

    # Noms des colonnes pour construire le JSON
    colonnes = [desc[0] for desc in curseur.description]
    curseur.close()
    con.close()

    if ligne is None:
        return jsonify({"erreur": "Aucun client avec ce code"}), 404

    return jsonify(dict(zip(colonnes, ligne))), 200

@app.route("/dao/clients/<int:id_client>/historique", methods=["GET"])
def obtenir_historique(id_client):
    con = connecter()
    curseur = con.cursor()
    curseur.execute(
        "SELECT mois_relatif, statut FROM historique_credit "
        "WHERE id_client = %s ORDER BY mois_relatif DESC",
        (id_client,),
    )
    lignes = curseur.fetchall()
    curseur.close()
    con.close()

    # Construire la liste des mois
    historique = []
    for ligne in lignes:
        historique.append({"mois_relatif": ligne[0], "statut": ligne[1]})

    return jsonify({"id_client": id_client, "historique": historique}), 200

if __name__ == "__main__":
    app.run(debug=True, port=5500)