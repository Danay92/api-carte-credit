from settings import db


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
