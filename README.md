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
- API Valet de la Banque du Canada : taux directeur

## Technologies

- Python, Flask
- PostgreSQL
- JWT, Swagger
- GitHub Actions

## Structure du projet

_À compléter au fur et à mesure._

## Auteure

Danay Betancourt Carballo