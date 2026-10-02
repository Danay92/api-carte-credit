# API Carte de Crédit

API REST qui fournit aux agents bancaires les données de crédit d'un client (profil, historique de crédit, vérification des sanctions) et une aide à la décision pour l'octroi d'une carte de crédit.

## Contexte

- **Domaine :** Services financiers (banque)
- **Thème :** Fournisseur de données pour le crédit
- **Utilisateur :** Agent bancaire
- **Objectif :** Obtenir rapidement les données d'un client et une décision : admissible ou non admissible

## Sources de données

- `application_record.csv` : profil des demandeurs (revenu, emploi, famille, logement)
- `credit_record.csv` : historique mensuel de crédit
- `sanctions.xml` : liste consolidée des sanctions canadiennes

## Technologies

- Python, pandas (ETL)
- Flask, Flask-SQLAlchemy
- PostgreSQL
- JWT
- Swagger (flasgger)
- Docker, Docker Compose
- Postman
- Git, GitHub

## Structure du projet

```
api-carte-credit/
├── client/            client Python en console
├── donnees/sql/       schéma de la base de données
├── docs/              Documentation
├── etl/               extraction, transformation, chargement
├── service_dao/       accès aux données (port 5500)
├── service_donnees/   service d'affaires (port 5001)
└── docker-compose.yml
```

## Exécution

1. Copier `.env.example` en `.env` et compléter les valeurs.
2. Démarrer les services : `docker compose up --build`
3. Charger les données : `python etl/pipeline_etl.py`
4. Ouvrir la documentation : http://localhost:5001/apidocs


## Auteure

Danay Betancourt Carballo