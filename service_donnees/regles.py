# Règles d'évaluation d'une demande de carte de crédit

SEUIL_REVENU = 50000                          # revenu annuel minimum
STATUTS_EN_RETARD = ["1", "2", "3", "4", "5"]  # 30 jours de retard ou plus
STATUTS_GRAVES = ["2", "3", "4", "5"]          # 60 jours de retard ou plus


def resumer_historique(historique):
    """Résume l'historique mois par mois en quelques indicateurs."""
    mois_en_retard = 0
    mois_retard_grave = 0
    pire_statut = None

    for mois in historique:
        statut = mois["statut"]

        if statut in STATUTS_EN_RETARD:
            mois_en_retard += 1
        if statut in STATUTS_GRAVES:
            mois_retard_grave += 1

        # Garder le statut le plus élevé ('C' et 'X' ne sont pas des retards)
        if statut.isdigit() and (pire_statut is None or statut > pire_statut):
            pire_statut = statut

    return {
        "nb_mois": len(historique),
        "mois_en_retard": mois_en_retard,
        "mois_retard_grave": mois_retard_grave,
        "pire_statut": pire_statut,
    }


def decider(client, resume, sanctionne):
    """Décide si le client est admissible et explique pourquoi."""
    motifs = []

    if sanctionne:
        motifs.append("Personne inscrite sur la liste des sanctions")

    if resume["mois_retard_grave"] > 0:
        motifs.append("Retard de paiement de 60 jours ou plus dans l'historique")

    if float(client["revenu_annuel"]) < SEUIL_REVENU:
        motifs.append(f"Revenu annuel inférieur à {SEUIL_REVENU}")

    if motifs:
        decision = "Non admissible"
    else:
        decision = "Admissible"

    return {"decision": decision, "motifs": motifs}