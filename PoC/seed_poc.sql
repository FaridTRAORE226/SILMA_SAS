-- ============================================================
-- seed_poc.sql — Données de test pour le Proof of Concept SILMA
-- ============================================================
-- À exécuter sur la base "silma" AVANT de lancer esp32_sim.py
--
-- Couvre les 4 scénarios de test :
--   1. Empreinte fp_id=1   -> employé actif, niveau suffisant -> accorde=true
--   2. Empreinte fp_id=99  -> inexistante                     -> accorde=false (rien à créer)
--   3. RFID uid=A1B2C3D4   -> carte ACTIVE, zone autorisée    -> accorde=true
--   4. RFID uid=DEADBEEF   -> inexistante                     -> accorde=false (rien à créer)
--
-- Usage :
--   mysql -u root -p silma < seed_poc.sql
-- ============================================================

USE silma;

-- 1. Zone de test
INSERT INTO zones (nom, description, niveau_requis, actif)
VALUES ('Zone Test PoC', 'Zone créée pour la validation du Proof of Concept', 1, 1);
SET @zone_id = LAST_INSERT_ID();

-- 2. Employé actif, empreinte_id = 1 (scénario empreinte autorisée)
INSERT INTO employes (nom, prenom, poste, service, niveau_acces, empreinte_id, actif, date_creation)
VALUES ('Traore', 'Test PoC', 'Technicien', 'Test', 1, 1, 1, NOW());

-- 3. Visiteur de test (nécessaire pour créer une visite/session)
INSERT INTO visiteurs (nom, prenom, entreprise, telephone, email, date_creation)
VALUES ('Visiteur', 'Test PoC', 'SILMA SAS', '00000000', 'test.poc@silma.bf', NOW());
SET @visiteur_id = LAST_INSERT_ID();

-- 4. Carte RFID + visite active liée (scénario RFID autorisée, uid = A1B2C3D4)
INSERT INTO cartes_rfid (uid, statut, actif)
VALUES ('A1B2C3D4', 'DISPONIBLE', 1);
SET @carte_id = LAST_INSERT_ID();

INSERT INTO visites (visiteur_id, carte_rfid_id, personne_visitee, motif, zones_autorisees, date_entree, statut)
VALUES (@visiteur_id, @carte_id, 'Traore Test PoC', 'Validation Proof of Concept', JSON_ARRAY(@zone_id), NOW(), 'EN_COURS');
SET @session_id = LAST_INSERT_ID();

UPDATE cartes_rfid
SET statut = 'ACTIVE', session_id = @session_id, date_activation = NOW()
WHERE id = @carte_id;

-- ============================================================
-- Vérification — note bien le zone_id affiché ci-dessous,
-- il doit correspondre à ZONE_ID_TEST dans esp32_sim.py
-- ============================================================
SELECT 'ZONE DE TEST'   AS info, id AS zone_id, nom, niveau_requis FROM zones WHERE id = @zone_id;
SELECT 'EMPLOYE TEST'   AS info, id, nom, prenom, empreinte_id, niveau_acces, actif FROM employes WHERE empreinte_id = 1;
SELECT 'CARTE RFID TEST' AS info, id, uid, statut, session_id FROM cartes_rfid WHERE uid = 'A1B2C3D4';
