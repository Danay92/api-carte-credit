import requests

# Adresse de l'API publique (service_donnees)
URL_API = "http://localhost:5001/api"

# Jeton JWT obtenu au login (vide au départ)
token = None


def se_connecter():
    global token
    nom_utilisateur = input("Nom d'utilisateur : ")
    mot_de_passe = input("Mot de passe : ")

    identifiants = {"nom_utilisateur": nom_utilisateur, "mot_de_passe": mot_de_passe}
    reponse = requests.post(f"{URL_API}/login", json=identifiants)

    if reponse.status_code == 200:
        token = reponse.json()
        print("Connexion réussie")
    else:
        print(f"Code : {reponse.status_code}")
        print(reponse.json())


def consulter_client():
    id_client = int(input("ID du client : "))
    reponse = requests.get(f"{URL_API}/clients/{id_client}")
    print(f"Code : {reponse.status_code}")
    print(reponse.json())


def consulter_resume():
    id_client = int(input("ID du client : "))
    reponse = requests.get(f"{URL_API}/clients/{id_client}/resume")
    print(f"Code : {reponse.status_code}")
    print(reponse.json())


def evaluer_demande():
    # Vérifier que l'agent est connecté
    if token is None:
        print("Vous devez d'abord vous connecter (option 5)")
        return

    id_client = int(input("ID du client : "))
    nom = input("Nom : ")
    prenom = input("Prénom : ")

    demande = {"id_client": id_client, "nom": nom, "prenom": prenom}
    # Envoyer le jeton dans l'en-tête Authorization
    entetes = {"Authorization": f"Bearer {token}"}
    reponse = requests.post(f"{URL_API}/evaluations", json=demande, headers=entetes)

    print(f"Code : {reponse.status_code}")
    resultat = reponse.json()
    if reponse.status_code == 201:
        print(f"Évaluation n° {resultat['id_evaluation']}")
        print(f"Décision : {resultat['decision']}")
        for motif in resultat["motifs"]:
            print(f"  - {motif}")
    else:
        print(resultat)


def consulter_evaluation():
    id_evaluation = int(input("Numéro de l'évaluation : "))
    reponse = requests.get(f"{URL_API}/evaluations/{id_evaluation}")
    print(f"Code : {reponse.status_code}")
    print(reponse.json())


# Menu principal
while True:
    print("\n=== API Carte de Crédit ===")
    print("1. Consulter un client")
    print("2. Résumé de l'historique")
    print("3. Évaluer une demande")
    print("4. Consulter une évaluation")
    print("5. Se connecter")
    print("0. Quitter")
    print("--------------------------")
    choix = input("Votre choix : ")

    if choix == "1":
        consulter_client()
    elif choix == "2":
        consulter_resume()
    elif choix == "3":
        evaluer_demande()
    elif choix == "4":
        consulter_evaluation()
    elif choix == "5":
        se_connecter()
    elif choix == "0":
        break
    else:
        print("Choix invalide")
