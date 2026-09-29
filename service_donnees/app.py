import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from regles import resumer_historique

load_dotenv()

app = Flask(__name__)

# Adresse du service DAO (lue dans le fichier .env)
URL_DAO = os.getenv("URL_DAO")


@app.route("/api/clients/<int:id_client>", methods=["GET"])
def obtenir_client(id_client):
    try:
        reponse = requests.get(f"{URL_DAO}/dao/clients/{id_client}")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code

@app.route("/api/clients/<int:id_client>/historique", methods=["GET"])
def obtenir_historique(id_client):
    try:
        reponse = requests.get(f"{URL_DAO}/dao/clients/{id_client}/historique")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code

@app.route("/api/sanctions", methods=["GET"])
def rechercher_sanction():
    try:
        # Transmettre les paramètres ?nom=... &prenom=... au DAO
        reponse = requests.get(f"{URL_DAO}/dao/sanctions", params=request.args)
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code

@app.route("/api/clients/<int:id_client>/resume", methods=["GET"])
def obtenir_resume(id_client):
    try:
        reponse = requests.get(f"{URL_DAO}/dao/clients/{id_client}/historique")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    historique = reponse.json()["historique"]
    resume = resumer_historique(historique)
    resume["id_client"] = id_client

    return jsonify(resume), 200

if __name__ == "__main__":
    app.run(debug=True, port=5001)