import pandas as pd

DOSSIER_BRUTES = "donnees/brutes"


def extraire_demandes():
    """Lit le fichier des demandes (application_record.csv)."""
    return pd.read_csv(f"{DOSSIER_BRUTES}/application_record.csv")


def extraire_historique():
    """Lit l'historique de crédit (credit_record.csv)."""
    return pd.read_csv(f"{DOSSIER_BRUTES}/credit_record.csv")


def extraire_sanctions():
    """Lit la liste des sanctions (sanctions.xml)."""
    return pd.read_xml(f"{DOSSIER_BRUTES}/sanctions.xml", xpath="//record", dtype=str)


if __name__ == "__main__":
    # Test rapide de l'extraction
    for nom, df in [("demandes", extraire_demandes()),
                    ("historique", extraire_historique()),
                    ("sanctions", extraire_sanctions())]:
        print(f"{nom} : {df.shape[0]} lignes, {df.shape[1]} colonnes")