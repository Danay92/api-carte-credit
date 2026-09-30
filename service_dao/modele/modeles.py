from settings import db
from sqlalchemy.dialects.postgresql import JSONB

# Profil des demandeurs
class Client(db.Model):
    __tablename__ = 'client'

    id_client = db.Column(db.BigInteger, primary_key=True)
    genre = db.Column(db.CHAR(1))
    possede_voiture = db.Column(db.Boolean)
    possede_immobilier = db.Column(db.Boolean)
    nb_enfants = db.Column(db.SmallInteger)
    revenu_annuel = db.Column(db.Numeric(12, 2))
    type_revenu = db.Column(db.String(30))
    niveau_education = db.Column(db.String(50))
    statut_familial = db.Column(db.String(30))
    type_logement = db.Column(db.String(30))
    age = db.Column(db.SmallInteger)
    annees_emploi = db.Column(db.Numeric(4, 1))
    tel_travail = db.Column(db.Boolean)
    tel_maison = db.Column(db.Boolean)
    courriel = db.Column(db.Boolean)
    profession = db.Column(db.String(50))
    nb_membres_famille = db.Column(db.SmallInteger)

    def en_dict(self):
        """Convertit le client en dictionnaire pour le JSON."""
        return {col.name: getattr(self, col.name) for col in self.__table__.columns}


# Historique mensuel de crédit
class HistoriqueCredit(db.Model):
    __tablename__ = 'historique_credit'

    id_client = db.Column(db.BigInteger, db.ForeignKey('client.id_client'), primary_key=True)
    mois_relatif = db.Column(db.SmallInteger, primary_key=True)
    statut = db.Column(db.CHAR(1))


# Liste des sanctions
class Sanction(db.Model):
    __tablename__ = 'sanction'

    id_sanction = db.Column(db.Integer, primary_key=True)
    pays = db.Column(db.String(200))
    nom_famille = db.Column(db.String(200))
    prenom = db.Column(db.String(300))
    entite = db.Column(db.Text)
    titre = db.Column(db.String(300))
    alias = db.Column(db.Text)
    date_naissance = db.Column(db.String(50))
    numero_omi = db.Column(db.String(20))
    annexe = db.Column(db.String(100))
    numero_article = db.Column(db.String(20))
    date_inscription = db.Column(db.Date)


# Historique des évaluations
class Evaluation(db.Model):
    __tablename__ = 'evaluation'

    id_evaluation = db.Column(db.Integer, primary_key=True)
    id_client = db.Column(db.BigInteger, db.ForeignKey('client.id_client'), nullable=False)
    nom = db.Column(db.String(200), nullable=False)
    prenom = db.Column(db.String(200))
    decision = db.Column(db.String(20), nullable=False)
    motifs = db.Column(JSONB, nullable=False)
    date_evaluation = db.Column(db.DateTime, server_default=db.func.now())

    def en_dict(self):
        """Convertit l'évaluation en dictionnaire pour le JSON."""
        return {
            'id_evaluation': self.id_evaluation,
            'id_client': self.id_client,
            'nom': self.nom,
            'prenom': self.prenom,
            'decision': self.decision,
            'motifs': self.motifs,
            'date_evaluation': self.date_evaluation.isoformat(),
        }

# Utilisateurs de l'API
class Utilisateur(db.Model):
    __tablename__ = 'utilisateur'

    id_utilisateur = db.Column(db.Integer, primary_key=True)
    nom_utilisateur = db.Column(db.String(80), unique=True, nullable=False)
    mot_de_passe_hash = db.Column(db.String(255), nullable=False)