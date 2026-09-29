import os

from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"postgresql+psycopg2://{os.getenv('DB_UTILISATEUR')}:{os.getenv('DB_MOT_DE_PASSE')}"
    f"@{os.getenv('DB_HOTE')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NOM')}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
