# SILMA SAS — Système de gestion des accès et de pointage du personnel

> Conception et développement d'un système de contrôle d'accès biométrique et RFID avec suivi de présence du personnel

---

## Auteur

**TRAORE Farid Fabrice**  
Licence Professionnelle en Génie Électrique, option Électronique et Informatique Industrielle  
Institut Supérieur de Technologies (IST) — Campus de Goughin, Ouagadougou, Burkina Faso  
Promotion 2023-2026  

Stage réalisé au sein de **SILMA SAS**, Ouagadougou

---

## Présentation du projet

Le système SILMA permet de :
- Contrôler l'accès aux zones sécurisées par **empreinte digitale (AS608)** ou **badge RFID (RC522)**
- Suivre les **présences et absences** du personnel en temps réel
- Gérer les **congés** avec workflow d'approbation
- Enregistrer les **visiteurs** avec attribution de badges temporaires
- Générer des **rapports de présence** par période et par service

L'architecture repose sur trois composantes : un backend API REST, une interface web multi-rôles, et un dispositif IoT embarqué.

---

## Structure du dépôt

```
SILMA_SAS/
├── Backend/        # API REST Python/Flask — 11 blueprints, auth JWT, MySQL 8.0
├── Frontend/       # Interface web HTML5/CSS3/JavaScript — 16 pages, 4 rôles
├── Firmware/       # Code Arduino ESP32 — contrôle d'accès biométrique + RFID
└── PoC/            # Scripts de simulation et données de test (Proof of Concept)
```

---

## Stack technique

| Couche | Technologies |
|---|---|
| Backend | Python 3, Flask, MySQL 8.0, JWT, bcrypt |
| Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| IoT / Embarqué | ESP32-WROOM-32, AS608, RC522, LCD 16×2 |
| Communication | API REST HTTP/JSON via Wi-Fi |

---

## Installation et lancement

### Prérequis
- Python 3.10+
- MySQL 8.0
- Arduino IDE (pour le firmware ESP32)

### Backend
```bash
cd Backend
pip install -r requirements.txt
cp .env.example .env       # Renseigner les variables d'environnement
python app.py              # Démarre sur http://127.0.0.1:5000
```

### Variables d'environnement (`.env`)
```
DB_HOST=localhost
DB_USER=votre_utilisateur
DB_PASSWORD=votre_mot_de_passe
DB_NAME=silma
JWT_SECRET_KEY=votre_cle_secrete
```

### Frontend
Ouvrir `Frontend/index.html` dans un navigateur ou servir via un serveur local.

### Firmware ESP32
1. Ouvrir `Firmware/silma_iot.ino` dans l'Arduino IDE
2. Renseigner `WIFI_SSID`, `WIFI_PASSWORD` et l'IP du serveur dans le fichier
3. Flasher sur l'ESP32-WROOM-32

### Proof of Concept (simulation logicielle)
```bash
cd PoC
# 1. Peupler la base de données de test
mysql -u root -p silma < seed_poc.sql

# 2. Lancer la simulation (backend doit être actif)
python esp32_sim.py
```

---

## Rôles utilisateurs

| Rôle | Accès |
|---|---|
| ADMIN | Gestion complète (employés, zones, utilisateurs, paramètres) |
| RH | Congés, rapports de présence |
| EMPLOYÉ | Consultation historique, demandes de congé |
| ACCUEIL | Enregistrement visiteurs, gestion badges RFID |

---

## Matériel requis (déploiement physique)

- ESP32-WROOM-32
- Capteur d'empreintes AS608 (interface UART)
- Lecteur RFID RC522 (interface SPI, 13,56 MHz)
- Afficheur LCD 16×2 (interface I2C)
- LED rouge + verte, buzzer actif 5V
- Raspberry Pi 4/5 (serveur local recommandé)

---

## Licence

Projet académique — tous droits réservés © 2026 TRAORE Farid Fabrice / SILMA SAS
