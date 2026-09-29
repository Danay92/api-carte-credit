from extraction import extraire_demandes, extraire_historique, extraire_sanctions
from transformation import transformer_clients, transformer_historique, transformer_sanctions
from chargement import connecter, vider_tables, charger_table


def executer_etl():
    # 1. Extraction et transformation
    clients = transformer_clients(extraire_demandes())
    historique = transformer_historique(extraire_historique(), clients)
    sanctions = transformer_sanctions(extraire_sanctions())

    # 2. Chargement (client avant historique_credit à cause de la clé étrangère)
    conn = connecter()
    vider_tables(conn)
    charger_table(conn, "client", clients)
    charger_table(conn, "historique_credit", historique)
    charger_table(conn, "sanction", sanctions)

    # 3. Valider tout d'un coup : si une étape échoue, rien n'est enregistré
    conn.commit()
    conn.close()
    print("ETL terminé")


if __name__ == "__main__":
    executer_etl()
