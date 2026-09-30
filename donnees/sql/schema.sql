-- ============================================================
-- Schéma de la base de données bd_carte_credit
-- Tables chargées par l'ETL
-- ============================================================

-- Profil des demandeurs (application_record.csv)
CREATE TABLE IF NOT EXISTS client (
    id_client            BIGINT PRIMARY KEY,
    genre                CHAR(1) NOT NULL,
    possede_voiture      BOOLEAN NOT NULL,
    possede_immobilier   BOOLEAN NOT NULL,
    nb_enfants           SMALLINT NOT NULL,
    revenu_annuel        NUMERIC(12,2) NOT NULL,
    type_revenu          VARCHAR(30) NOT NULL,
    niveau_education     VARCHAR(50) NOT NULL,
    statut_familial      VARCHAR(30) NOT NULL,
    type_logement        VARCHAR(30) NOT NULL,
    age                  SMALLINT NOT NULL,
    annees_emploi        NUMERIC(4,1),
    tel_travail          BOOLEAN NOT NULL,
    tel_maison           BOOLEAN NOT NULL,
    courriel             BOOLEAN NOT NULL,
    profession           VARCHAR(50),
    nb_membres_famille   SMALLINT NOT NULL
);

-- Historique mensuel de crédit (credit_record.csv)
CREATE TABLE IF NOT EXISTS historique_credit (
    id_client     BIGINT NOT NULL REFERENCES client(id_client),
    mois_relatif  SMALLINT NOT NULL,
    statut        CHAR(1) NOT NULL
                  CHECK (statut IN ('0','1','2','3','4','5','C','X')),
    PRIMARY KEY (id_client, mois_relatif)
);

-- Liste consolidée des sanctions autonomes canadiennes (Affaires mondiales Canada)
CREATE TABLE IF NOT EXISTS sanction (
    id_sanction       SERIAL PRIMARY KEY,
    pays              VARCHAR(200) NOT NULL,
    nom_famille       VARCHAR(200),
    prenom            VARCHAR(300),
    entite            TEXT,
    titre             VARCHAR(300),
    alias             TEXT,
    date_naissance    VARCHAR(50),
    numero_omi        VARCHAR(20),
    annexe            VARCHAR(100),
    numero_article    VARCHAR(20) NOT NULL,
    date_inscription  DATE NOT NULL
);

-- Taux directeur (API Valet, Banque du Canada)
CREATE TABLE IF NOT EXISTS taux_directeur (
    date_taux  DATE PRIMARY KEY,
    taux       NUMERIC(5,2) NOT NULL
);

-- Historique des évaluations (créées par l'API)
CREATE TABLE IF NOT EXISTS evaluation (
    id_evaluation    SERIAL PRIMARY KEY,
    id_client        BIGINT NOT NULL REFERENCES client(id_client),
    nom              VARCHAR(200) NOT NULL,
    prenom           VARCHAR(200),
    decision         VARCHAR(20) NOT NULL
                     CHECK (decision IN ('Admissible', 'Non admissible')),
    motifs           JSONB NOT NULL DEFAULT '[]',
    date_evaluation  TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Utilisateurs de l'API
CREATE TABLE IF NOT EXISTS utilisateur (
    id_utilisateur     SERIAL PRIMARY KEY,
    nom_utilisateur    VARCHAR(80) NOT NULL UNIQUE,
    mot_de_passe_hash  VARCHAR(255) NOT NULL
);