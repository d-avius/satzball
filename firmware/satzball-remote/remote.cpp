// Satzball-Fernbedienung (Hauptlogik): zwei Tasten, Bluetooth-Tastatur, ohne Ein/Aus-Schalter.
//
// Board: Seeed XIAO nRF52840 (Arduino-Core "Seeed nRF52 Boards", nicht mbed)
// oder, mit -DSATZBALL_E73, das frei verdrahtete Ebyte E73-2G4M08S1C
// (Board "Satzball E73" aus firmware/e73-board). Die E73-Variante hat nur eine
// einfarbige LED; Farben werden dort zu Blinkmustern (siehe README).
// Die Fernbedienung meldet sich am Tablet als Bluetooth-Tastatur "Satzball"
// und sendet die Tasten, die die Satzball-App schon versteht (siehe config.h).
//
// Bedienung
//   oben kurz (D7)        Punkt links       (Pfeil links)
//   unten kurz (D8)       Punkt rechts      (Pfeil rechts)
//   beide kurz            Rückgängig        (Backspace)
//   beide 1,5 s halten    Wiederholen       (Pfeil hoch; LED blinkt blau = jetzt loslassen)
//   beide 6 s halten      Kopplungen löschen und neu koppeln (LED blinkt türkis)
//   eine Taste 3 s        Status: Knopfzelle grün/gelb/rot, danach blau = verbunden
//
// Energie
//   Ohne Schalter schläft die Fernbedienung im System OFF des nRF52840 (wenige
//   µA). Jede Taste weckt sie; der Weckdruck wird nach dem Wiederverbinden noch
//   gesendet, wenn das innerhalb von WAKE_SEND_TIMEOUT_MS klappt.
//   Schlafen: 15 min nach dem letzten Tastendruck (verbunden) oder 60 s ohne
//   Verbindung. Klemmt eine Taste beim Einschlafen (z. B. im Gehäuse oder in
//   der Hosentasche), weckt nur ihr Loslassen kurz auf, und die Fernbedienung
//   schläft sofort weiter, ohne Bluetooth zu starten.

#include <Arduino.h>
#include <bluefruit.h>
#include "config.h"
#include "gesture.h"

#if defined(SATZBALL_E73)
  #define DEBUG_PORT Serial1   // TX an Pad 1, USB-UART-Adapter mit 3,3 V
#else
  #define DEBUG_PORT Serial    // USB
#endif

#if DEBUG_SERIAL
  #define DBG(...) do { DEBUG_PORT.printf(__VA_ARGS__); DEBUG_PORT.println(); } while (0)
#else
  #define DBG(...) do {} while (0)
#endif

// GPREGRET2 bleibt im System OFF erhalten. Obere 4 Bit: Kennung, untere 2 Bit:
// welche Taste beim Einschlafen klemmte (Bit0 links, Bit1 rechts).
static const uint8_t SLEEP_MAGIC = 0xA0;

BLEDis bledis;
BLEHidAdafruit blehid;
BLEBas blebas;

static Gesture gesture(GestureConfig(DEBOUNCE_MS, REDO_HOLD_MS, PAIR_HOLD_MS, STATUS_HOLD_MS));

static uint16_t connHandle = BLE_CONN_HANDLE_INVALID;
static uint32_t lastActivity = 0;   // letzte Tastenbewegung oder Verbindungsaufbau
static uint32_t advSince = 0;       // seit wann ohne Verbindung
static uint32_t advTimeout = ADV_SLEEP_MS;
static uint32_t lastBattery = 0;
static uint16_t vbatMv = 2800;
static bool lowBattery = false;

// Kleine Warteschlange für Tasten, die vor dem (Wieder-)Verbinden gedrückt wurden.
struct Pending { uint8_t key; uint32_t at; };
static Pending queue[4];
static uint8_t queued = 0;
static uint32_t securedSince = 0;
static uint32_t lastAdvBlink = 0;

// ---------------------------------------------------------------- Hilfen

static inline uint32_t nrfPin(uint32_t arduinoPin) { return g_ADigitalPinMap[arduinoPin]; }

static bool pinLatched(uint32_t arduinoPin) {
  uint32_t p = nrfPin(arduinoPin);
  NRF_GPIO_Type* port = (p >= 32) ? NRF_P1 : NRF_P0;
  return port->LATCH & (1UL << (p & 31));
}

static void clearLatches() {
  NRF_P0->LATCH = NRF_P0->LATCH;
  NRF_P1->LATCH = NRF_P1->LATCH;
}

static inline bool downLeft()  { return digitalRead(PIN_BTN_LEFT) == LOW; }
static inline bool downRight() { return digitalRead(PIN_BTN_RIGHT) == LOW; }

#if defined(SATZBALL_E73)
// Einfarbige LED, aktiv HIGH: jede Farbe heißt einfach "an".
static void led(bool r, bool g, bool b) {
  digitalWrite(PIN_LED_MONO, (r || g || b) ? HIGH : LOW);
}
static void ledInit() { pinMode(PIN_LED_MONO, OUTPUT); led(false, false, false); }
#else
static void led(bool r, bool g, bool b) {
  digitalWrite(PIN_LED_R, r ? LOW : HIGH);
  digitalWrite(PIN_LED_G, g ? LOW : HIGH);
  digitalWrite(PIN_LED_B, b ? LOW : HIGH);
}
static void ledInit() {
  pinMode(PIN_LED_R, OUTPUT);
  pinMode(PIN_LED_G, OUTPUT);
  pinMode(PIN_LED_B, OUTPUT);
  led(false, false, false);
}
#endif

static void blink(bool r, bool g, bool b, uint8_t n, uint16_t onMs, uint16_t offMs) {
  for (uint8_t i = 0; i < n; i++) {
    led(r, g, b); delay(onMs);
    led(false, false, false); if (i + 1 < n) delay(offMs);
  }
}

#if defined(SATZBALL_E73)
static void flashDeepPowerDown() {}   // E73: kein externer Flash
#else
// Onboard-QSPI-Flash (P25Q16H) wird nicht benutzt. Im Standby zieht er einige
// µA, im Deep Power-Down unter 1 µA. Befehl 0xB9 per Bit-Banging, SPI-Modus 0.
static void flashDeepPowerDown() {
  const uint32_t CS = 25, SCK = 21, MOSI = 20;  // P0.25, P0.21, P0.20 (SIO0)
  nrf_gpio_cfg_output(CS);   nrf_gpio_pin_set(CS);
  nrf_gpio_cfg_output(SCK);  nrf_gpio_pin_clear(SCK);
  nrf_gpio_cfg_output(MOSI); nrf_gpio_pin_clear(MOSI);
  // WP (P0.22) und HOLD (P0.23) inaktiv HIGH halten.
  nrf_gpio_cfg_output(22); nrf_gpio_pin_set(22);
  nrf_gpio_cfg_output(23); nrf_gpio_pin_set(23);
  nrf_gpio_pin_clear(CS);
  const uint8_t cmd = 0xB9;
  for (int8_t bit = 7; bit >= 0; bit--) {
    if (cmd & (1 << bit)) nrf_gpio_pin_set(MOSI); else nrf_gpio_pin_clear(MOSI);
    nrf_gpio_pin_set(SCK);
    nrf_gpio_pin_clear(SCK);
  }
  nrf_gpio_pin_set(CS);
  // SCK und MOSI als Eingang mit Pull-down: kein Querstrom, CS bleibt HIGH.
  nrf_gpio_cfg_input(SCK, NRF_GPIO_PIN_PULLDOWN);
  nrf_gpio_cfg_input(MOSI, NRF_GPIO_PIN_PULLDOWN);
}
#endif

// VDD des nRF52840 = Knopfzelle (XIAO: minus Schottky-Diode).
// Interne Referenz 0,6 V, Verstärkung 1/6 -> Messbereich 0..3,6 V.
static uint16_t readBatteryMv() {
  analogReference(AR_INTERNAL);
  analogReadResolution(12);
  uint32_t sum = 0;
  for (int i = 0; i < 8; i++) sum += analogReadVDD();
  return (uint16_t)((sum / 8) * 3600UL / 4095UL);
}

static uint8_t batteryPercent(uint16_t mv) {
  // VDD hinter der Schottky-Diode: CR2032 lange flach, gegen Ende steiler Abfall.
#if defined(SATZBALL_E73)
  // Zelle direkt an VDD, ohne Diode.
  static const uint16_t tab[][2] = {
    {3000, 100}, {2900, 85}, {2800, 65}, {2700, 45}, {2600, 25},
    {2500, 12}, {2300, 3}, {2150, 0}};
#else
  static const uint16_t tab[][2] = {
    {2800, 100}, {2700, 85}, {2600, 65}, {2500, 45}, {2400, 25},
    {2300, 12}, {2100, 3}, {1900, 0}};
#endif
  if (mv >= tab[0][0]) return 100;
  for (unsigned i = 1; i < sizeof(tab) / sizeof(tab[0]); i++) {
    if (mv >= tab[i][0]) {
      uint16_t v0 = tab[i][0], v1 = tab[i - 1][0], p0 = tab[i][1], p1 = tab[i - 1][1];
      return p0 + (uint32_t)(mv - v0) * (p1 - p0) / (v1 - v0);
    }
  }
  return 0;
}

// ---------------------------------------------------------------- Tiefschlaf

[[noreturn]] static void goToSleep() {
  DBG("Tiefschlaf");
  led(false, false, false);

  // Bluetooth sauber beenden (falls schon gestartet).
  uint8_t sdEnabled = 0;
  sd_softdevice_is_enabled(&sdEnabled);
  if (sdEnabled) {
    Bluefruit.Advertising.restartOnDisconnect(false);
    Bluefruit.Advertising.stop();
    if (connHandle != BLE_CONN_HANDLE_INVALID) {
      Bluefruit.disconnect(connHandle);
      for (int i = 0; i < 50 && Bluefruit.connected(); i++) delay(10);
    }
  }

  flashDeepPowerDown();

  // Weckquellen: freie Taste weckt beim Drücken (LOW), klemmende Taste beim
  // Loslassen (HIGH). So weckt eine dauerhaft gedrückte Taste nicht ständig.
  uint8_t stuck = 0;
  const uint32_t pins[2] = {nrfPin(PIN_BTN_LEFT), nrfPin(PIN_BTN_RIGHT)};
  const bool down[2] = {downLeft(), downRight()};
  for (int i = 0; i < 2; i++) {
    if (down[i]) stuck |= (1 << i);
    nrf_gpio_cfg_sense_input(pins[i], NRF_GPIO_PIN_PULLUP,
                             down[i] ? NRF_GPIO_PIN_SENSE_HIGH : NRF_GPIO_PIN_SENSE_LOW);
  }
  clearLatches();

  const uint8_t reg = SLEEP_MAGIC | stuck;
  if (sdEnabled) {
    sd_power_gpregret_clr(1, 0xFF);
    sd_power_gpregret_set(1, reg);
    sd_power_system_off();
  }
  NRF_POWER->GPREGRET2 = reg;
  NRF_POWER->SYSTEMOFF = 1;
  for (;;) __WFE();
}

// ---------------------------------------------------------------- Bluetooth

static void onConnect(uint16_t conn) {
  connHandle = conn;
  lastActivity = millis();
  securedSince = 0;
  advTimeout = ADV_SLEEP_MS;
  DBG("verbunden");
}

static void onDisconnect(uint16_t conn, uint8_t reason) {
  (void)conn;
  connHandle = BLE_CONN_HANDLE_INVALID;
  advSince = millis();
  DBG("getrennt, Grund 0x%02X", reason);
}

static void startBle() {
  Bluefruit.autoConnLed(false);
  Bluefruit.configPrphBandwidth(BANDWIDTH_NORMAL);
  Bluefruit.begin();
  Bluefruit.setTxPower(BLE_TX_POWER);
  Bluefruit.setName(BLE_NAME);
  Bluefruit.Periph.setConnIntervalMS(BLE_CONN_MIN_MS, BLE_CONN_MAX_MS);
  Bluefruit.Periph.setConnSlaveLatency(BLE_SLAVE_LATENCY);
  Bluefruit.Periph.setConnSupervisionTimeoutMS(BLE_SUP_TIMEOUT_MS);
  Bluefruit.Periph.setConnectCallback(onConnect);
  Bluefruit.Periph.setDisconnectCallback(onDisconnect);

  bledis.setManufacturer("Satzball");
  bledis.setModel("Fernbedienung 2 Tasten");
  bledis.begin();
  blehid.begin();
  blebas.begin();
  blebas.write(batteryPercent(vbatMv));

  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addAppearance(BLE_APPEARANCE_HID_KEYBOARD);
  Bluefruit.Advertising.addService(blehid);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);  // 20 ms schnell, dann 152,5 ms
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);               // Ende bestimmt goToSleep()
  advSince = millis();
}

static void sendNow(uint8_t key) {
  uint8_t kc[6] = {key, 0, 0, 0, 0, 0};
  blehid.keyboardReport(connHandle, 0, kc);
  blehid.keyRelease(connHandle);
}

static void sendKey(uint8_t key) {
  if (connHandle != BLE_CONN_HANDLE_INVALID) {
    sendNow(key);
#if defined(SATZBALL_E73)
    blink(true, false, false, lowBattery ? 2 : 1, LED_FLASH_MS, 80);  // 2 Blitze = Zelle bald leer
#else
    if (lowBattery) blink(true, false, false, 1, LED_FLASH_MS, 0);
    else blink(false, true, false, 1, LED_FLASH_MS, 0);
#endif
    return;
  }
  // Noch nicht verbunden: merken und nach dem Verbinden senden.
  if (queued < sizeof(queue) / sizeof(queue[0])) queue[queued++] = {key, millis()};
  if (!Bluefruit.Advertising.isRunning()) Bluefruit.Advertising.start(0);
}

static void flushQueue() {
  if (connHandle == BLE_CONN_HANDLE_INVALID || !queued) return;
  // Warten, bis die Verbindung verschlüsselt ist und der Host die
  // HID-Benachrichtigungen wieder abonniert hat, sonst verwirft er die Taste.
  BLEConnection* c = Bluefruit.Connection(connHandle);
  const uint32_t now = millis();
  if (!c || !c->secured()) { securedSince = 0; return; }
  if (!securedSince) securedSince = now;
  if (now - securedSince < 300) return;
  for (uint8_t i = 0; i < queued; i++) {
    if (now - queue[i].at <= WAKE_SEND_TIMEOUT_MS) {
      sendNow(queue[i].key);
      delay(20);
    }
  }
  queued = 0;
  blink(false, true, false, 1, LED_FLASH_MS, 0);
}

static void dropStaleQueue() {
  const uint32_t now = millis();
  uint8_t j = 0;
  for (uint8_t i = 0; i < queued; i++)
    if (now - queue[i].at <= WAKE_SEND_TIMEOUT_MS) queue[j++] = queue[i];
  queued = j;
}

static void showStatus() {
#if defined(SATZBALL_E73)
  // Einfarbig: 3 / 2 / 1 Blinker = Zelle voll / halb / bald leer.
  const uint8_t n = vbatMv >= VBAT_STATUS_GOOD_MV ? 3 : vbatMv >= VBAT_STATUS_MID_MV ? 2 : 1;
  blink(true, false, false, n, 150, 250);
  delay(800);
#else
  if (vbatMv >= VBAT_STATUS_GOOD_MV) blink(false, true, false, 3, 150, 200);      // grün
  else if (vbatMv >= VBAT_STATUS_MID_MV) blink(true, true, false, 3, 150, 200);   // gelb
  else blink(true, false, false, 3, 150, 200);                                    // rot
  delay(400);
#endif
  if (connHandle != BLE_CONN_HANDLE_INVALID) blink(false, false, true, 1, 600, 0);
  else blink(false, false, true, 5, 60, 120);  // schnell blau: sucht Verbindung
}

static void resetPairing() {
  blink(false, true, true, 6, 80, 80);
  Bluefruit.Advertising.restartOnDisconnect(true);
  if (connHandle != BLE_CONN_HANDLE_INVALID) {
    Bluefruit.disconnect(connHandle);
    for (int i = 0; i < 50 && Bluefruit.connected(); i++) delay(10);
  }
  Bluefruit.Periph.clearBonds();
  if (!Bluefruit.Advertising.isRunning()) Bluefruit.Advertising.start(0);
  advSince = millis();
  advTimeout = PAIR_ADV_SLEEP_MS;
}

// ---------------------------------------------------------------- Start

void remoteSetup() {
  // Zuerst die Tasten lesen: der Weckdruck kann sehr kurz sein.
  pinMode(PIN_BTN_LEFT, INPUT_PULLUP);
  pinMode(PIN_BTN_RIGHT, INPUT_PULLUP);
  delayMicroseconds(50);
  const bool l = downLeft(), r = downRight();
  const bool latchL = pinLatched(PIN_BTN_LEFT), latchR = pinLatched(PIN_BTN_RIGHT);
  clearLatches();

  const uint8_t reg = NRF_POWER->GPREGRET2;
  NRF_POWER->GPREGRET2 = 0;
  const bool fromSleep = (reg & 0xF0) == SLEEP_MAGIC;
  const uint8_t stuck = fromSleep ? (reg & 0x03) : 0;

  // Onboard-Akkuteiler aus (P0.14 als Eingang ohne Pull, kein Querstrom), LEDs aus.
  // Der Core setzt P0.14 beim Start auf HIGH; mit Knopfzelle unnötig.
#ifdef VBAT_ENABLE
  pinMode(VBAT_ENABLE, INPUT);
#endif
  ledInit();
  flashDeepPowerDown();

#if DEBUG_SERIAL
  DEBUG_PORT.begin(115200);
#if !defined(SATZBALL_E73)
  for (int i = 0; i < 200 && !Serial; i++) delay(10);
#endif
#endif

  // Welche freie Taste hat geweckt? Klemmende Tasten (stuck) wecken nur beim
  // Loslassen, das ist kein Tastendruck.
  const bool wakeL = !(stuck & 1) && (l || latchL);
  const bool wakeR = !(stuck & 2) && (r || latchR);
  if (fromSleep && !wakeL && !wakeR) goToSleep();   // nur losgelassen: weiterschlafen

  vbatMv = readBatteryMv();
  lowBattery = vbatMv < VBAT_LOW_MV;
  if (vbatMv < VBAT_OFF_MV) {
    blink(true, false, false, 3, 100, 150);
    goToSleep();
  }

  // Tastenauswertung mit dem aktuellen Zustand starten. Klemmende Tasten, die
  // noch gedrückt sind, bleiben gesperrt, bis sie losgelassen werden.
  const uint32_t now = millis();
  gesture.preset(now, l, r);
  gesture.lockUntilReleased(l && (stuck & 1), r && (stuck & 2));

  // Weckdruck war schon vorbei, bevor wir lesen konnten: als Punkt merken.
  if (fromSleep && !l && !r) {
    if (latchL && latchR) queue[queued++] = {KEY_UNDO, now};
    else if (latchL) queue[queued++] = {KEY_LEFT, now};
    else if (latchR) queue[queued++] = {KEY_RIGHT, now};
  }

  startBle();
  lastActivity = lastBattery = millis();
  DBG("Start, Zelle %u mV, aus Schlaf %d, klemmt %u", vbatMv, fromSleep, stuck);
}

// ---------------------------------------------------------------- Hauptschleife

void remoteLoop() {
  const uint32_t now = millis();
  const bool l = downLeft(), r = downRight();
  static bool prevL = false, prevR = false;
  if (l != prevL || r != prevR) {   // nur Flanken zählen: eine klemmende Taste hält nicht wach
    prevL = l; prevR = r;
    lastActivity = now;
  }

  switch (gesture.update(now, l, r)) {
    case EV_LEFT:      sendKey(KEY_LEFT); break;
    case EV_RIGHT:     sendKey(KEY_RIGHT); break;
    case EV_UNDO:      sendKey(KEY_UNDO); break;
    case EV_REDO:      sendKey(KEY_REDO); break;
    case EV_HINT_REDO: blink(false, false, true, 1, 60, 0); break;
    case EV_PAIR:      resetPairing(); break;
    case EV_STATUS:    showStatus(); break;
    default: break;
  }

  const bool connected = connHandle != BLE_CONN_HANDLE_INVALID;
  dropStaleQueue();
  if (connected) flushQueue();

  // Zellspannung regelmäßig prüfen, nur in Ruhe (Messung dauert ~1 ms).
  if (gesture.idle() && now - lastBattery >= BATTERY_INTERVAL_MS) {
    lastBattery = now;
    vbatMv = readBatteryMv();
    lowBattery = vbatMv < VBAT_LOW_MV;
    if (connected) blebas.notify(batteryPercent(vbatMv));
    else blebas.write(batteryPercent(vbatMv));
    if (vbatMv < VBAT_OFF_MV) {
      blink(true, false, false, 3, 100, 150);
      goToSleep();
    }
  }

  // Einschlafen. Eine Taste, die ohne Änderung gedrückt bleibt, klemmt
  // (Gehäuse, Hosentasche): dann nach STUCK_SLEEP_MS schlafen.
  const uint32_t quiet = now - lastActivity;
  if (gesture.anyDown()) {
    if (quiet >= STUCK_SLEEP_MS) goToSleep();
  } else if (connected) {
    if (quiet >= IDLE_SLEEP_MS) goToSleep();
  } else {
    const uint32_t since = max(advSince, lastActivity);
    if (now - since >= advTimeout) goToSleep();
    // Sucht Verbindung: alle 3 s kurz blau.
    if (now - lastAdvBlink >= 3000) {
      lastAdvBlink = now;
      blink(false, false, true, 1, 5, 0);
    }
  }

  delay(gesture.anyDown() ? POLL_MS : IDLE_POLL_MS);
}
