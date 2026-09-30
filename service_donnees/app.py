import datetime
import functools
import os

import jwt
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flasgger import Swagger

from regles import resumer_historique, decider

load_dotenv()

app = Flask(__name__)
app.config['SECRET'] = os.getenv("SECRET_JWT")

# Documentation Swagger (accessible sur /apidocs)
template = {
    "info": {
        "title": "API Carte de Crédit",
        "description": "Fournisseur de données de crédit et aide à la décision",
        "version": "1.0",
    },
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Saisir : Bearer <votre_jeton>",
        }
    },
}
swagger = Swagger(app, template=template)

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
    """
    Créer un compte utilisateur
    ---
    tags:
      - Authentification
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            nom_utilisateur:
              type: string
              example: agent1
            mot_de_passe:
              type: string
              example: motdepasse123
    responses:
      201:
        description: Utilisateur créé
      503:
        description: Service de données indisponible
    """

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
    """
    Se connecter et obtenir un jeton JWT
    ---
    tags:
      - Authentification
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            nom_utilisateur:
              type: string
              example: agent1
            mot_de_passe:
              type: string
              example: motdepasse123
    responses:
      200:
        description: Jeton JWT valide 30 minutes
      400:
        description: Nom d'utilisateur ou mot de passe manquant
      401:
        description: Informations de connexion invalides
    """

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
    """
    Profil d'un client
    ---
    tags:
      - Clients
    parameters:
      - name: id_client
        in: path
        type: integer
        required: true
        description: Identifiant du client
        example: 5008804
    responses:
      200:
        description: Profil du client
      404:
        description: Aucun client avec ce code
      503:
        description: Service de données indisponible
    """
    try:
        reponse = requests.get(f"{URL_DAO}/dao/clients/{id_client}")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code


@app.route("/api/clients/<int:id_client>/historique", methods=["GET"])
def obtenir_historique(id_client):
    """
    Historique de crédit mois par mois
    ---
    tags:
      - Clients
    parameters:
      - name: id_client
        in: path
        type: integer
        required: true
        description: Identifiant du client
        example: 5008804
    responses:
      200:
        description: "Liste des mois : mois_relatif (0 = mois courant) et statut (0-5, C, X)"
      503:
        description: Service de données indisponible
    """
    try:
        reponse = requests.get(f"{URL_DAO}/dao/clients/{id_client}/historique")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code


@app.route("/api/clients/<int:id_client>/resume", methods=["GET"])
def obtenir_resume(id_client):
    """
    Résumé de l'historique de crédit
    ---
    tags:
      - Clients
    parameters:
      - name: id_client
        in: path
        type: integer
        required: true
        description: Identifiant du client
        example: 5008804
    responses:
      200:
        description: Nombre de mois, mois en retard, retards graves et pire statut
      503:
        description: Service de données indisponible
    """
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
    """
    Rechercher une personne dans la liste des sanctions
    ---
    tags:
      - Sanctions
    parameters:
      - name: nom
        in: query
        type: string
        required: true
        description: Nom de famille
        example: Balaba
      - name: prenom
        in: query
        type: string
        required: false
        description: Prénom (recherche partielle)
        example: Dmitry
    responses:
      200:
        description: "trouve : true ou false, et la liste des résultats"
      400:
        description: Le paramètre nom est obligatoire
      503:
        description: Service de données indisponible
    """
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
    """
    Évaluer une demande de carte de crédit
    ---
    tags:
      - Évaluations
    security:
      - Bearer: []
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            id_client:
              type: integer
              example: 5008804
            nom:
              type: string
              example: Balaba
            prenom:
              type: string
              example: Dmitry
    responses:
      201:
        description: Évaluation enregistrée (décision, motifs, numéro d'évaluation)
      400:
        description: Les champs id_client et nom sont obligatoires
      401:
        description: Jeton manquant, invalide ou expiré
      404:
        description: Aucun client avec ce code
      503:
        description: Service de données indisponible
    """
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
    """
    Consulter une évaluation enregistrée
    ---
    tags:
      - Évaluations
    parameters:
      - name: id_evaluation
        in: path
        type: integer
        required: true
        description: Numéro de l'évaluation
        example: 1
    responses:
      200:
        description: Évaluation enregistrée
      404:
        description: Aucune évaluation avec ce code
      503:
        description: Service de données indisponible
    """
    try:
        reponse = requests.get(f"{URL_DAO}/dao/evaluations/{id_evaluation}")
    except requests.exceptions.ConnectionError:
        return jsonify({"erreur": "Service de données indisponible"}), 503

    return jsonify(reponse.json()), reponse.status_code


if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True, port=5001)