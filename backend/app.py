from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

# --- Enregistrement des blueprints ---
from routes.auth      import auth_bp
from routes.employes  import employes_bp
from routes.zones     import zones_bp
from routes.acces     import acces_bp
from routes.visiteurs import visiteurs_bp
from routes.sessions  import visites_bp
from routes.cartes    import cartes_bp
from routes.presence  import presence_bp
from routes.conges    import conges_bp
from routes.rapports  import rapports_bp
from routes.utilisateurs import utilisateurs_bp

app.register_blueprint(auth_bp,      url_prefix='/api/auth')
app.register_blueprint(employes_bp,  url_prefix='/api/employes')
app.register_blueprint(zones_bp,     url_prefix='/api/zones')
app.register_blueprint(acces_bp,     url_prefix='/api/acces')
app.register_blueprint(visiteurs_bp, url_prefix='/api/visiteurs')
app.register_blueprint(visites_bp,   url_prefix='/api/visites')      # corrigé : sessions → visites
app.register_blueprint(cartes_bp,    url_prefix='/api/cartes')
app.register_blueprint(presence_bp,  url_prefix='/api/presences')    # corrigé : presence → presences
app.register_blueprint(conges_bp,    url_prefix='/api/conges')
app.register_blueprint(rapports_bp,  url_prefix='/api/rapports')
app.register_blueprint(utilisateurs_bp, url_prefix='/api/utilisateurs')
# --- Route de test ---
@app.route('/ping')
def ping():
    return {"message": "SILMA backend OK"}, 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
