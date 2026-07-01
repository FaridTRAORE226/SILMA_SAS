import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """
    Retourne une connexion MySQL à la base SILMA.
    Les paramètres sont lus depuis le fichier .env
    """
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'silma'),
        charset='utf8mb4'
    )
