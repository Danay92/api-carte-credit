import pandas as pd

def transformer_clients(df):
    """Nettoie les demandes et les convertit au format de la table client."""

    # 1. Supprimer les identifiants en double
    #    (même ID avec des données différentes : on ne sait pas lequel est le bon)
    df = df[~df["ID"].duplicated(keep=False)].copy()

    # 2. Âge en années (DAYS_BIRTH est négatif : jours avant la demande)
    df["age"] = (-df["DAYS_BIRTH"] // 365).astype(int)

    # 3. Années d'emploi (365243 = sans emploi ou retraité -> NULL)
    df["annees_emploi"] = (-df["DAYS_EMPLOYED"] / 365).round(1)
    df.loc[df["DAYS_EMPLOYED"] == 365243, "annees_emploi"] = None

    # 4. Y/N -> booléen
    df["possede_voiture"] = df["FLAG_OWN_CAR"] == "Y"
    df["possede_immobilier"] = df["FLAG_OWN_REALTY"] == "Y"

    # 5. 0/1 -> booléen
    df["tel_travail"] = df["FLAG_WORK_PHONE"] == 1
    df["tel_maison"] = df["FLAG_PHONE"] == 1
    df["courriel"] = df["FLAG_EMAIL"] == 1

    # 6. Nombre de membres de la famille : décimal -> entier
    df["nb_membres_famille"] = df["CNT_FAM_MEMBERS"].astype(int)

    # 7. Renommer les autres colonnes en français
    df = df.rename(columns={
        "ID": "id_client",
        "CODE_GENDER": "genre",
        "CNT_CHILDREN": "nb_enfants",
        "AMT_INCOME_TOTAL": "revenu_annuel",
        "NAME_INCOME_TYPE": "type_revenu",
        "NAME_EDUCATION_TYPE": "niveau_education",
        "NAME_FAMILY_STATUS": "statut_familial",
        "NAME_HOUSING_TYPE": "type_logement",
        "OCCUPATION_TYPE": "profession",
    })

    # 8. Garder seulement les colonnes de la table client, dans le même ordre
    colonnes = [
        "id_client", "genre", "possede_voiture", "possede_immobilier",
        "nb_enfants", "revenu_annuel", "type_revenu", "niveau_education",
        "statut_familial", "type_logement", "age", "annees_emploi",
        "tel_travail", "tel_maison", "courriel", "profession",
        "nb_membres_famille",
    ]
    return df[colonnes]

def transformer_historique(df, clients):
    """Garde seulement l'historique des clients présents dans la table client."""

    # 1. Garder seulement les ID qui existent dans clients (clé étrangère)
    df = df[df["ID"].isin(clients["id_client"])].copy()

    # 2. Renommer les colonnes en français
    df = df.rename(columns={
        "ID": "id_client",
        "MONTHS_BALANCE": "mois_relatif",
        "STATUS": "statut",
    })

    return df[["id_client", "mois_relatif", "statut"]]

def transformer_sanctions(df):
    """Renomme les colonnes du XML au format de la table sanction."""

    df = df.rename(columns={
        "Country-Pays": "pays",
        "LastName-NomDeFamille": "nom_famille",
        "GivenName-Prenom": "prenom",
        "EntityOrShip-EntiteOuNavire": "entite",
        "TitleOrShipType-TitreOuTypeDeNavire": "titre",
        "Aliases-Alias": "alias",
        "DateOfBirthOrShipBuildDate-DateDeNaissanceOuDateDeConstructionDuNavire": "date_naissance",
        "ShipIMONumber-NumeroOMIDuNavire": "numero_omi",
        "Schedule-Annexe": "annexe",
        "Item-NumeroDarticle": "numero_article",
        "DateOfListing-DateDinscription": "date_inscription",
    })

    colonnes = [
        "pays", "nom_famille", "prenom", "entite", "titre", "alias",
        "date_naissance", "numero_omi", "annexe", "numero_article",
        "date_inscription",
    ]
    return df[colonnes]

if __name__ == "__main__":
    # Test rapide de la transformation
    from extraction import extraire_demandes, extraire_historique

    clients = transformer_clients(extraire_demandes())
    print(f"Clients : {len(clients)} lignes")

    brut = extraire_historique()
    historique = transformer_historique(brut, clients)
    print(f"Historique avant : {len(brut)} lignes")
    print(f"Historique après : {len(historique)} lignes")
    print(historique["statut"].value_counts())

    from extraction import extraire_sanctions

    sanctions = transformer_sanctions(extraire_sanctions())
    print(f"Sanctions : {len(sanctions)} lignes")
    print(sanctions.head())
    print(sanctions.isna().sum())