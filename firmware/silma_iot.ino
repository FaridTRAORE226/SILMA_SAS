/*
 * silma_iot.ino — Firmware ESP32 pour le système SILMA SAS
 * 
 * Contrôle d'accès biométrique et RFID
 * Matériel : ESP32-WROOM-32 + AS608 + RC522 + LCD 16x2 + LED + Buzzer
 * 
 * Architecture :
 *   - Boîtier lecteur  : AS608 (UART) + RC522 (SPI) + LED + Buzzer
 *   - Boîtier contrôleur : ESP32 + alimentation (relié par câble)
 * 
 * Communication : HTTP POST vers backend Flask via Wi-Fi
 * 
 * Auteur : TRAORE Farid Fabrice — Licence Pro Génie Électrique / Info Industrielle
 * Établissement : IST Ouagadougou — Promotion 2023-2026
 * Stage : SILMA SAS, Ouagadougou, Burkina Faso
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <Adafruit_Fingerprint.h>
#include <SPI.h>
#include <MFRC522.h>

// ─── Configuration Wi-Fi ────────────────────────────────────────────────────
const char* WIFI_SSID     = "VOTRE_SSID";        // À remplacer
const char* WIFI_PASSWORD = "VOTRE_MOT_DE_PASSE"; // À remplacer

// ─── Configuration serveur ──────────────────────────────────────────────────
const char* SERVER_URL    = "http://192.168.1.100:5000"; // IP du Raspberry Pi
const int   ZONE_ID       = 1; // ID de la zone surveillée par ce dispositif

// ─── Broches ESP32 ──────────────────────────────────────────────────────────
// AS608 (empreinte digitale) — UART2
#define AS608_RX   16
#define AS608_TX   17

// RC522 (RFID) — SPI
#define RC522_SS   5
#define RC522_RST  22

// Signalisation
#define LED_VERT   25
#define LED_ROUGE  26
#define BUZZER     27

// ─── Objets périphériques ───────────────────────────────────────────────────
HardwareSerial         as608Serial(2);
Adafruit_Fingerprint   finger(&as608Serial);
MFRC522                rfid(RC522_SS, RC522_RST);
LiquidCrystal_I2C      lcd(0x27, 16, 2);

// ─── Setup ──────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);

  // GPIO
  pinMode(LED_VERT,  OUTPUT);
  pinMode(LED_ROUGE, OUTPUT);
  pinMode(BUZZER,    OUTPUT);
  digitalWrite(LED_ROUGE, HIGH); // Rouge par défaut (système en init)

  // LCD
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("SILMA SAS");
  lcd.setCursor(0, 1);
  lcd.print("Initialisation...");

  // Wi-Fi
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connexion Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi connecte : " + WiFi.localIP().toString());

  // AS608
  as608Serial.begin(57600, SERIAL_8N1, AS608_RX, AS608_TX);
  finger.begin(57600);
  if (finger.verifyPassword()) {
    Serial.println("AS608 detecte");
  } else {
    Serial.println("ERREUR : AS608 non detecte");
  }

  // RC522
  SPI.begin();
  rfid.PCD_Init();
  Serial.println("RC522 detecte");

  // Prêt
  digitalWrite(LED_ROUGE, LOW);
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Systeme pret");
  lcd.setCursor(0, 1);
  lcd.print("Appuyez/Badgez");
}

// ─── Loop ───────────────────────────────────────────────────────────────────
void loop() {
  // Vérification RFID en priorité
  if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
    String uid = "";
    for (byte i = 0; i < rfid.uid.size; i++) {
      if (rfid.uid.uidByte[i] < 0x10) uid += "0";
      uid += String(rfid.uid.uidByte[i], HEX);
    }
    uid.toUpperCase();
    Serial.println("Badge RFID lu : " + uid);
    verifierRFID(uid);
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
    delay(2000);
    return;
  }

  // Vérification empreinte digitale
  int fp = lireEmpreinte();
  if (fp > 0) {
    Serial.println("Empreinte ID : " + String(fp));
    verifierEmpreinte(fp);
    delay(2000);
  }
}

// ─── Lecture empreinte ──────────────────────────────────────────────────────
int lireEmpreinte() {
  uint8_t p = finger.getImage();
  if (p != FINGERPRINT_OK) return -1;

  p = finger.image2Tz();
  if (p != FINGERPRINT_OK) return -1;

  p = finger.fingerSearch();
  if (p == FINGERPRINT_OK) {
    return finger.fingerID;
  }
  return 0;
}

// ─── Vérification empreinte via API ─────────────────────────────────────────
void verifierEmpreinte(int fpId) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Verification...");

  if (WiFi.status() != WL_CONNECTED) {
    afficherRefus("Wi-Fi perdu");
    return;
  }

  HTTPClient http;
  String url = String(SERVER_URL) + "/api/acces/verify/fingerprint";
  http.begin(url);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<128> doc;
  doc["fp_id"]   = fpId;
  doc["zone_id"] = ZONE_ID;
  String payload;
  serializeJson(doc, payload);

  int code = http.POST(payload);
  if (code == 200) {
    String response = http.getString();
    StaticJsonDocument<256> res;
    deserializeJson(res, response);
    bool accorde = res["accorde"];
    String nom   = res["employe"] | "Inconnu";
    if (accorde) {
      afficherAcces(nom);
    } else {
      afficherRefus("Acces refuse");
    }
  } else {
    afficherRefus("Erreur serveur");
  }
  http.end();
}

// ─── Vérification RFID via API ───────────────────────────────────────────────
void verifierRFID(String uid) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Verification...");

  if (WiFi.status() != WL_CONNECTED) {
    afficherRefus("Wi-Fi perdu");
    return;
  }

  HTTPClient http;
  String url = String(SERVER_URL) + "/api/acces/verify/rfid";
  http.begin(url);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<128> doc;
  doc["uid"]     = uid;
  doc["zone_id"] = ZONE_ID;
  String payload;
  serializeJson(doc, payload);

  int code = http.POST(payload);
  if (code == 200) {
    String response = http.getString();
    StaticJsonDocument<128> res;
    deserializeJson(res, response);
    bool accorde = res["accorde"];
    if (accorde) {
      afficherAcces("Visiteur");
    } else {
      afficherRefus("Badge invalide");
    }
  } else {
    afficherRefus("Erreur serveur");
  }
  http.end();
}

// ─── Affichage accès autorisé ────────────────────────────────────────────────
void afficherAcces(String nom) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("ACCES AUTORISE");
  lcd.setCursor(0, 1);
  lcd.print(nom.substring(0, 16));
  digitalWrite(LED_VERT, HIGH);
  tone(BUZZER, 1000, 200);
  delay(2000);
  digitalWrite(LED_VERT, LOW);
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Systeme pret");
  lcd.setCursor(0, 1);
  lcd.print("Appuyez/Badgez");
}

// ─── Affichage accès refusé ──────────────────────────────────────────────────
void afficherRefus(String raison) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("ACCES REFUSE");
  lcd.setCursor(0, 1);
  lcd.print(raison.substring(0, 16));
  digitalWrite(LED_ROUGE, HIGH);
  tone(BUZZER, 400, 800);
  delay(2000);
  digitalWrite(LED_ROUGE, LOW);
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Systeme pret");
  lcd.setCursor(0, 1);
  lcd.print("Appuyez/Badgez");
}
