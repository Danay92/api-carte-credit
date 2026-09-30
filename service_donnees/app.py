import datetime
import functools
import os

import jwt
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

from regles import resumer_historique, decider

load_dotenv()

app = Flask(__name__)
app.config['SECRET'] = os.getenv("SECRET_JWT")

# Adresse du service DAO (lue dans le fichier .env)
URL_DAO = os.getenv("URL_DAO")


# --- AUTHORIZATION DECORATOR ---
def token_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # 1. Vérifier si l'en-tête Authorization est présent
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']

            # 2. S'assurer que le format commence par "Bearer "
            if auth_header.startswith("Bearer "):
                header_parts = auth_header.split(" ")

                # S'assurer qu'on a bien deux morceaux : ["Bearer", "<le_token>"]
                if len(header_parts) == 2:
                    token = header_parts[1].strip('"')

        try:
            # 3. Décoder et valider le jeton
            data = jwt.decode(token, app.config['SECRET'], algorithms=["HS256"])

            # 4. Injecter l'utilisateur dans le contexte de la requête
            request.current_user = data['sub']

        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Le jeton a expiré !"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "Le jeton est invalide !"}), 401

        return f(*args, **kwargs)

    return decorated


# --- AUTHENTIFICATION ---
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json()
    nom_utilisateur = data["nom_utilisateur"]
    mot_de_passe = data["mot_de_passe"]

    # Hash du mot de passe
    mot_de_passe_hash = generate_password_hash(mot_de_passe)

    try:
        reponse = requests.post(f"{URL_DAO}/dao/utilisateurs",
                                json={"nom_utilisateur": nom_utilisateur,
                                      "mot_de_passe_hash": mot_de_passe_hash})
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code


@app.route("/api/login", methods=["POST"])
def login():
    auth_data = request.get_json()
    if not auth_data or "nom_utilisateur" not in auth_data or "mot_de_passe" not in auth_data:
        return jsonify({"message": "Nom d'utilisateur ou mot de passe manquant"}), 400

    nom_utilisateur = auth_data["nom_utilisateur"]
    mot_de_passe = auth_data["mot_de_passe"]

    # Chercher l'utilisateur dans la table (via le DAO)
    try:
        reponse = requests.get(f"{URL_DAO}/dao/utilisateurs/{nom_utilisateur}")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    # Vérifier le mot de passe avec le hash enregistré
    if reponse.status_code == 200 and check_password_hash(reponse.json()["mot_de_passe_hash"], mot_de_passe):
        expiration = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)
        payload = {
            'sub': nom_utilisateur,
            'exp': expiration
        }
        token = jwt.encode(payload, app.config['SECRET'], algorithm='HS256')
        return jsonify(token), 200

    return jsonify({"message": "Informations de connexion invalides"}), 401


# --- DONNÉES DES CLIENTS ---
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


@app.route("/api/sanctions", methods=["GET"])
def rechercher_sanction():
    try:
        # Transmettre les paramètres ?nom=...&prenom=... au DAO
        reponse = requests.get(f"{URL_DAO}/dao/sanctions", params=request.args)
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code


# --- ÉVALUATIONS ---
@app.route("/api/evaluations", methods=["POST"])
@token_required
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