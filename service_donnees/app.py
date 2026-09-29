import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from regles import resumer_historique, decider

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

@app.route("/api/evaluations", methods=["POST"])
def evaluer_demande():
    # 1. Lire et valider les données envoyées par l'agent
    donnees = request.get_json(silent=True)
    if not donnees or "id_client" not in donnees or "nom" not in donnees:
        return jsonify({"erreur": "Les champs id_client et nom sont obligatoires"}), 400

    id_client = donnees["id_client"]
    nom = donnees["nom"]
    prenom = donnees.get("prenom", "")

    # 2. Demander les données au DAO
    try:
        rep_client = requests.get(f"{URL_DAO}/dao/clients/{id_client}")
        rep_historique = requests.get(f"{URL_DAO}/dao/clients/{id_client}/historique")
        rep_sanctions = requests.get(f"{URL_DAO}/dao/sanctions",
                                     params={"nom": nom, "prenom": prenom})
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    if rep_client.status_code == 404:
        return jsonify(rep_client.json()), 404

    # 3. Appliquer les règles
    client = rep_client.json()
    resume = resumer_historique(rep_historique.json()["historique"])
    sanctionne = rep_sanctions.json()["trouve"]
    resultat = decider(client, resume, sanctionne)

    # 4. Enregistrer l'évaluation dans la base (via le DAO)
    evaluation = {
        "id_client": id_client,
        "nom": nom,
        "prenom": prenom,
        "decision": resultat["decision"],
        "motifs": resultat["motifs"],
    }
    try:
        rep_evaluation = requests.post(f"{URL_DAO}/dao/evaluations", json=evaluation)
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    # 5. Répondre à l'agent avec la décision et le numéro d'évaluation
    enregistree = rep_evaluation.json()
    resultat["id_evaluation"] = enregistree["id_evaluation"]
    resultat["date_evaluation"] = enregistree["date_evaluation"]
    resultat["id_client"] = id_client
    resultat["resume"] = resume

    return jsonify(resultat), 201

@app.route("/api/evaluations/<int:id_evaluation>", methods=["GET"])
def obtenir_evaluation(id_evaluation):
    try:
        reponse = requests.get(f"{URL_DAO}/dao/evaluations/{id_evaluation}")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code

if __name__ == "__main__":
    app.run(debug=True, port=5001)