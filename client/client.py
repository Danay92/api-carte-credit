import requests

# Adresse de l'API publique (service_donnees)
URL_API = "http://localhost:5001/api"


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
    id_client = int(input("ID du client : "))
    nom = input("Nom : ")
    prenom = input("Prénom : ")

    demande = {"id_client": id_client, "nom": nom, "prenom": prenom}
    reponse = requests.post(f"{URL_API}/evaluations", json=demande)

    print(f"Code : {reponse.status_code}")
    resultat = reponse.json()
    if reponse.status_code == 200:
        print(f"Décision : {resultat['decision']}")
        for motif in resultat["motifs"]:
            print(f"  - {motif}")
    else:
        print(resultat)


# Menu principal
while True:
    print("\n=== API Carte de Crédit ===")
    print("1. Consulter un client")
    print("2. Résumé de l'historique")
    print("3. Évaluer une demande")
    print("0. Quitter")
    print("--------------------------")
    choix = input("Votre choix : ")

    if choix == "1":
        consulter_client()
    elif choix == "2":
        consulter_resume()
    elif choix == "3":
        evaluer_demande()
    elif choix == "0":
        break
    else:
        print("Choix invalide")
