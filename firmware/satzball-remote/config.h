// Einstellungen der Satzball-Fernbedienung. Alles Hardware- und
// Zeitabhängige steht hier, damit die Firmware selbst nicht angefasst werden muss.
#pragma once

// ---------- Pinbelegung ----------
// Taster schalten gegen GND, interne Pull-ups, keine externen Bauteile.
// Obere Taste = Punkt links, untere = Punkt rechts; zum Tauschen einfach die
// beiden Zeilen tauschen.
#if defined(SATZBALL_E73)
// Variante E73: Ebyte E73-2G4M08S1C frei verdrahtet (hardware/e73/), Board
// "Satzball E73" aus firmware/e73-board. CR2032 direkt an VDD/VDDH, ohne Diode.
// Im flachen Clip-Gehäuse (hardware/e73/clip-flach) liegt die Platine um 180°
// gedreht (LED unten), dort ist die obere Taste also die an Pad 6. Für alle
// anderen E73-Gehäuse PLATINE_GEDREHT auf 0 stellen.
#ifndef PLATINE_GEDREHT
#define PLATINE_GEDREHT 1
#endif
#if PLATINE_GEDREHT
#define PIN_BTN_LEFT    D1   // P1.13  Pad 6  Taste OBEN
#define PIN_BTN_RIGHT   D0   // P0.28  Pad 4  Taste UNTEN
#else
#define PIN_BTN_LEFT    D0   // P0.28  Pad 4  Taste OBEN
#define PIN_BTN_RIGHT   D1   // P1.13  Pad 6  Taste UNTEN
#endif
#define PIN_LED_MONO    D2   // P0.02  Pad 7  eine LED über 1 kΩ, Kathode an GND
#else
// Variante XIAO: Seeed XIAO nRF52840, abgestimmt mit hardware/elektronik.
// Die Taster sitzen über und unter dem um 90° gedrehten XIAO (Draufsicht,
// USB-C rechts). D7/D8 sind sonst UART-RX bzw. SPI-SCK; beides wird nicht
// benutzt (Debug läuft über USB).
// Gilt unverändert für den Super52840 (XIAO-Klon, gleiche Pins), siehe
// hardware/super52840. Dort zeigt USB-C nach unten.
#define PIN_BTN_LEFT    D7   // P1.12  Taste OBEN
#define PIN_BTN_RIGHT   D8   // P1.13  Taste UNTEN

// Onboard-RGB-LED (aktiv LOW). Versorgung: CR2032 über Schottky BAT85 an 3V3,
// VDD = Zelle minus 0,2–0,4 V. Die Spannung wird intern über VDD gemessen. Der Onboard-Akkuteiler
// (P0.31/P0.14) und der LiPo-Lader werden nicht benutzt; P0.14 bleibt Eingang,
// damit über den Teiler kein Strom fließt.
#define PIN_LED_R       LED_RED
#define PIN_LED_G       LED_GREEN
#define PIN_LED_B       LED_BLUE
#endif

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

// ---------- Knopfzelle (CR2032, Werte = VDD in Ruhe, ohne Funklast) ----------
#if defined(SATZBALL_E73)
// Zelle direkt an VDD: frisch ca. 3,0–3,2 V, leer ca. 2,2 V.
#define VBAT_LOW_MV           2550   // Doppelblitz statt Einzelblitz bei jedem Tastendruck
#define VBAT_OFF_MV           2150   // darunter sofort Tiefschlaf (Zelle leer)
#define VBAT_STATUS_GOOD_MV   2850   // Status: 3 Blinker
#define VBAT_STATUS_MID_MV    2650   // Status: 2 Blinker, darunter 1
#else
// Zellspannung minus Schottky-Diode: frisch ca. 2,7–2,8 V, leer ca. 2,0 V.
#define VBAT_LOW_MV           2300   // rote LED statt grün bei jedem Tastendruck
#define VBAT_OFF_MV           1900   // darunter sofort Tiefschlaf (Zelle leer)
#define VBAT_STATUS_GOOD_MV   2600   // Status grün
#define VBAT_STATUS_MID_MV    2400   // Status gelb, darunter rot
#endif
#define LED_FLASH_MS          5      // Rückmeldung pro Taste; kurz, weil die LED mA zieht

// ---------- Bluetooth ----------
#define BLE_NAME              "Satzball"
#define BLE_TX_POWER          0      // dBm; sichere Reichweite übers Spielfeld, auch am Körper; CR2032 verkraftet die Spitzen mit 100 µF Puffer
// Verbindungsparameter: 15–30 ms Intervall, Slave-Latenz 20 (Ruhe ~0,6 s),
// erlaubt von iOS und Android. Ein Tastendruck wird trotzdem im nächsten
// Intervall gesendet, weil Latenz nur das Zuhören in Ruhe überspringt.
#define BLE_CONN_MIN_MS       15
#define BLE_CONN_MAX_MS       30
#define BLE_SLAVE_LATENCY     20
#define BLE_SUP_TIMEOUT_MS    4000

// 1 = Debug-Ausgaben über USB-Seriell (E73: über Serial1, TX an Pad 1, 3,3-V-
// USB-UART-Adapter; erhöht den Stromverbrauch nicht im
// Tiefschlaf, aber im Betrieb). Für den Einsatz 0 lassen.
#define DEBUG_SERIAL          0
