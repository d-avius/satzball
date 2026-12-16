// Einstellungen der Satzball-Fernbedienung. Alles Hardware- und
// Zeitabhängige steht hier, damit die Firmware selbst nicht angefasst werden muss.
#pragma once

// ---------- Pinbelegung (Seeed XIAO nRF52840, abgestimmt mit hardware/elektronik) ----------
// Taster schalten gegen GND, interne Pull-ups, keine externen Bauteile.
#define PIN_BTN_LEFT    D0   // P0.02  Taste LINKS
#define PIN_BTN_RIGHT   D1   // P0.03  Taste RECHTS

// Onboard-RGB-LED (aktiv LOW). Versorgung über Knopfzelle (CR2032, 3 V):
// Die Spannung wird intern über VDD gemessen. Der Onboard-Akkuteiler
// (P0.31/P0.14) und der LiPo-Lader werden nicht benutzt; P0.14 bleibt Eingang,
// damit über den Teiler kein Strom fließt.
#define PIN_LED_R       LED_RED
#define PIN_LED_G       LED_GREEN
#define PIN_LED_B       LED_BLUE

// ---------- Tastenbelegung in der Satzball-App (app.js, keydown) ----------
// Keine Buchstaben: 'z'/'y' sind auf deutschem Tablet-Layout vertauscht.
#define KEY_LEFT        HID_KEY_ARROW_LEFT   // Punkt links
#define KEY_RIGHT       HID_KEY_ARROW_RIGHT  // Punkt rechts
#define KEY_UNDO        HID_KEY_BACKSPACE    // Rückgängig
#define KEY_REDO        HID_KEY_ARROW_UP     // Wiederholen

// ---------- Zeiten ----------
#define POLL_MS               5      // Tastenabfrage während einer Geste
#define IDLE_POLL_MS          10     // Tastenabfrage in Ruhe (CPU schläft dazwischen)
#define DEBOUNCE_MS           25
#define REDO_HOLD_MS          1500   // beide halten -> Wiederholen
#define PAIR_HOLD_MS          6000   // beide halten -> Kopplung zurücksetzen
#define STATUS_HOLD_MS        3000   // eine Taste halten -> Status-LED

#define IDLE_SLEEP_MS         (15UL * 60 * 1000) // verbunden, keine Taste -> Tiefschlaf
#define STUCK_SLEEP_MS        (30UL * 1000)      // Taste klemmt -> Tiefschlaf
#define ADV_SLEEP_MS          (60UL * 1000)      // nicht verbunden -> Tiefschlaf
#define PAIR_ADV_SLEEP_MS     (180UL * 1000)     // nach Kopplungs-Reset länger sichtbar
#define WAKE_SEND_TIMEOUT_MS  5000   // Weckdruck wird gesendet, wenn die Verbindung bis dahin steht
#define BATTERY_INTERVAL_MS   (60UL * 1000)

// ---------- Knopfzelle (CR2032, Lithium 3 V) ----------
// Gemessen wird in Ruhe (ohne Funklast). Unter Last bricht die Zelle kurz ein,
// das ist normal und wird nicht ausgewertet.
#define VBAT_LOW_MV           2500   // rote LED statt grün bei jedem Tastendruck
#define VBAT_OFF_MV           2000   // darunter sofort Tiefschlaf (Zelle leer)
#define LED_FLASH_MS          5      // Rückmeldung pro Taste; kurz, weil die LED mA zieht

// ---------- Bluetooth ----------
#define BLE_NAME              "Satzball"
#define BLE_TX_POWER          0      // dBm; reicht übers Spielfeld, Spitzenstrom bleibt knopfzellenfreundlich
// Verbindungsparameter: 15–30 ms Intervall, Slave-Latenz 20 (Ruhe ~0,6 s),
// erlaubt von iOS und Android. Ein Tastendruck wird trotzdem im nächsten
// Intervall gesendet, weil Latenz nur das Zuhören in Ruhe überspringt.
#define BLE_CONN_MIN_MS       15
#define BLE_CONN_MAX_MS       30
#define BLE_SLAVE_LATENCY     20
#define BLE_SUP_TIMEOUT_MS    4000

// 1 = Debug-Ausgaben über USB-Seriell (erhöht den Stromverbrauch nicht im
// Tiefschlaf, aber im Betrieb). Für den Einsatz 0 lassen.
#define DEBUG_SERIAL          0
