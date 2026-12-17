// Tastenauswertung der Satzball-Fernbedienung (zwei Tasten).
//
// Reine Logik ohne Arduino-Abhängigkeit, damit sie auf dem PC getestet werden
// kann (siehe firmware/test). Eingabe sind die rohen Pegel beider Tasten und
// die aktuelle Zeit in ms; Ausgabe ist höchstens ein Ereignis pro Aufruf.
//
// Grundidee: Eine "Geste" beginnt, sobald eine Taste gedrückt ist, und endet
// erst, wenn beide Tasten wieder losgelassen sind. Waren während der Geste
// irgendwann beide Tasten gleichzeitig gedrückt, ist es eine Zwei-Tasten-
// Geste (Rückgängig/Wiederholen), sonst ein einzelner Punkt. Ausgewertet wird
// beim Loslassen. Dadurch kann ein gleichzeitiger Druck nie versehentlich
// zusätzlich einen Punkt zählen, egal welche Taste minimal früher kam.
#pragma once
#include <stdint.h>

enum GestureEvent : uint8_t {
  EV_NONE = 0,
  EV_LEFT,        // Taste links kurz: Punkt links
  EV_RIGHT,       // Taste rechts kurz: Punkt rechts
  EV_UNDO,        // beide kurz: Rückgängig
  EV_REDO,        // beide lang (>= redoMs), beim Loslassen: Wiederholen
  EV_HINT_REDO,   // beide erreichen redoMs: Rückmeldung "jetzt loslassen = Wiederholen"
  EV_PAIR,        // beide sehr lang (>= pairMs): Kopplungen löschen, neu koppeln
  EV_STATUS,      // eine Taste sehr lang (>= statusMs): Akku/Verbindung per LED zeigen
};

struct GestureConfig {
  uint16_t debounceMs; // Pegel muss so lange stabil sein
  uint16_t redoMs;     // beide so lange halten = Wiederholen statt Rückgängig
  uint16_t pairMs;     // beide so lange halten = Kopplung zurücksetzen
  uint16_t statusMs;   // eine Taste so lange halten = Status, kein Punkt
  GestureConfig(uint16_t debounce = 25, uint16_t redo = 1500, uint16_t pair = 6000,
                uint16_t status = 3000)
      : debounceMs(debounce), redoMs(redo), pairMs(pair), statusMs(status) {}
};

class Gesture {
public:
  explicit Gesture(const GestureConfig& c = GestureConfig()) : cfg(c) {}

  // rawLeft/rawRight: true = gedrückt (bereits invertiert, Taster gegen GND).
  GestureEvent update(uint32_t now, bool rawLeft, bool rawRight);

  // Beim Start nach dem Aufwachen: Tasten, die schon gedrückt sind, als
  // stabil übernehmen (ohne Entprellzeit), damit der Weckdruck zählt.
  void preset(uint32_t now, bool left, bool right);

  // Taste sperren, bis sie losgelassen wird (z. B. Taste klemmt am Gehäuse).
  void lockUntilReleased(bool left, bool right);

  bool idle() const { return !active && !stable[0] && !stable[1]; }
  bool anyDown() const { return stable[0] || stable[1]; }

private:
  GestureConfig cfg;
  bool stable[2] = {false, false};   // entprellter Zustand
  bool lastRaw[2] = {false, false};
  uint32_t rawSince[2] = {0, 0};
  bool locked[2] = {false, false};

  bool active = false;      // Geste läuft
  bool sawBoth = false;     // irgendwann beide gleichzeitig
  bool sawMask[2] = {false, false};
  uint32_t startMs = 0;     // erste Taste gedrückt
  uint32_t bothMs = 0;      // Zeitpunkt, ab dem beide gedrückt waren
  bool hintSent = false;
  bool consumed = false;    // Ereignis schon ausgelöst (Pair/Status), beim Loslassen nichts mehr
  bool pendingRelease = false;
};
