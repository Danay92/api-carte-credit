from flask import jsonify, request

from settings import app, db
from modele.modeles import Client, HistoriqueCredit, Sanction, Evaluation, Utilisateur


@app.route("/dao/clients/<int:id_client>", methods=["GET"])
def obtenir_client(id_client):
    client = db.session.get(Client, id_client)

    if client is None:
        return jsonify({"erreur": "Aucun client avec ce code"}), 404

    return jsonify(client.en_dict()), 200

@app.route("/dao/clients/<int:id_client>/historique", methods=["GET"])
def obtenir_historique(id_client):
    lignes = db.session.execute(
        db.select(HistoriqueCredit)
        .where(HistoriqueCredit.id_client == id_client)
        .order_by(HistoriqueCredit.mois_relatif.desc())
    ).scalars()

    # Construire la liste des mois
    historique = []
    for ligne in lignes:
        historique.append({"mois_relatif": ligne.mois_relatif, "statut": ligne.statut})

    return jsonify({"id_client": id_client, "historique": historique}), 200

@app.route("/dao/sanctions", methods=["GET"])
def rechercher_sanction():
    # Paramètres de la requête : /dao/sanctions?nom=...&prenom=...
    nom = request.args.get("nom")
    prenom = request.args.get("prenom", "")

    if not nom:
        return jsonify({"erreur": "Le paramètre nom est obligatoire"}), 400

    lignes = db.session.execute(
        db.select(Sanction)
        .where(db.func.lower(Sanction.nom_famille) == nom.lower())
        .where(Sanction.prenom.ilike(f"%{prenom}%"))
    ).scalars()

    resultats = []
    for ligne in lignes:
        resultats.append({
            "nom_famille": ligne.nom_famille,
            "prenom": ligne.prenom,
            "pays": ligne.pays,
            "date_naissance": ligne.date_naissance,
            "date_inscription": str(ligne.date_inscription),
        })

    return jsonify({"trouve": len(resultats) > 0, "resultats": resultats}), 200

@app.route("/dao/evaluations", methods=["POST"])
def creer_evaluation():
    data = request.get_json()

    evaluation = Evaluation(
        id_client=data["id_client"],
        nom=data["nom"],
        prenom=data.get("prenom", ""),
        decision=data["decision"],
        motifs=data["motifs"],
    )
    db.session.add(evaluation)
    db.session.commit()

    return jsonify(evaluation.en_dict()), 201

@app.route("/dao/evaluations/<int:id_evaluation>", methods=["GET"])
def obtenir_evaluation(id_evaluation):
    evaluation = db.session.get(Evaluation, id_evaluation)

    if evaluation is None:
        return jsonify({"erreur": "Aucune évaluation avec ce code"}), 404

    return jsonify(evaluation.en_dict()), 200


@app.route("/dao/utilisateurs", methods=["POST"])
def creer_utilisateur():
    data = request.get_json()
    utilisateur = Utilisateur(nom_utilisateur=data["nom_utilisateur"],
                              mot_de_passe_hash=data["mot_de_passe_hash"])
    db.session.add(utilisateur)
    db.session.commit()
    return jsonify({"id_utilisateur": utilisateur.id_utilisateur,
                    "nom_utilisateur": utilisateur.nom_utilisateur}), 201

@app.route("/dao/utilisateurs/<string:nom_utilisateur>", methods=["GET"])
def obtenir_utilisateur(nom_utilisateur):
    # Le "where sur username" indiqué par le professeur
    utilisateur = db.session.execute(
        db.select(Utilisateur).where(Utilisateur.nom_utilisateur == nom_utilisateur)
    ).scalar()
    if utilisateur is None:
        return jsonify({"erreur": "Utilisateur introuvable"}), 404
    return jsonify({"nom_utilisateur": utilisateur.nom_utilisateur,
                    "mot_de_passe_hash": utilisateur.mot_de_passe_hash}), 200

if __name__ == "__main__":
    app.run(host='0.0.0.0',debug=True, port=5500)

