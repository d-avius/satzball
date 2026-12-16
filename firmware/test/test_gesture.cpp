// Host-Test der Tastenauswertung:  make -C firmware/test
#include "../satzball-remote/gesture.h"
#include <cstdio>
#include <vector>
#include <string>

static const char* name(GestureEvent e) {
  switch (e) {
    case EV_NONE: return "NONE";
    case EV_LEFT: return "LEFT";
    case EV_RIGHT: return "RIGHT";
    case EV_UNDO: return "UNDO";
    case EV_REDO: return "REDO";
    case EV_HINT_REDO: return "HINT_REDO";
    case EV_PAIR: return "PAIR";
    case EV_STATUS: return "STATUS";
  }
  return "?";
}

// Ein Schritt: ab Zeitpunkt t gelten die Pegel l/r.
struct Step { uint32_t t; bool l, r; };

// Simuliert in 5-ms-Schritten (wie die Firmware) bis tEnd.
static std::vector<GestureEvent> run(const std::vector<Step>& steps, uint32_t tEnd,
                                     Gesture g = Gesture()) {
  std::vector<GestureEvent> out;
  size_t i = 0;
  bool l = false, r = false;
  for (uint32_t t = 0; t <= tEnd; t += 5) {
    while (i < steps.size() && steps[i].t <= t) { l = steps[i].l; r = steps[i].r; i++; }
    GestureEvent e = g.update(t, l, r);
    if (e != EV_NONE) out.push_back(e);
  }
  return out;
}

static int fails = 0, total = 0;
static void expect(const char* what, const std::vector<GestureEvent>& got,
                   const std::vector<GestureEvent>& want) {
  total++;
  if (got == want) { printf("ok    %s\n", what); return; }
  fails++;
  std::string g, w;
  for (auto e : got) { g += name(e); g += ' '; }
  for (auto e : want) { w += name(e); w += ' '; }
  printf("FAIL  %s: bekommen [%s] erwartet [%s]\n", what, g.c_str(), w.c_str());
}

int main() {
  expect("links kurz", run({{100, 1, 0}, {200, 0, 0}}, 1000), {EV_LEFT});
  expect("rechts kurz", run({{100, 0, 1}, {180, 0, 0}}, 1000), {EV_RIGHT});
  expect("links 1 s gehalten zählt trotzdem", run({{100, 1, 0}, {1100, 0, 0}}, 2000), {EV_LEFT});
  expect("zu kurzer Störimpuls (10 ms) wird ignoriert", run({{100, 1, 0}, {110, 0, 0}}, 1000), {});
  expect("Prellen beim Drücken ergibt einen Punkt",
         run({{100, 1, 0}, {103, 0, 0}, {106, 1, 0}, {109, 0, 0}, {112, 1, 0}, {300, 0, 0}, {303, 1, 0}, {306, 0, 0}}, 1000),
         {EV_LEFT});
  expect("zwei Punkte nacheinander",
         run({{100, 1, 0}, {200, 0, 0}, {400, 0, 1}, {500, 0, 0}}, 1000), {EV_LEFT, EV_RIGHT});
  expect("beide gleichzeitig = Rückgängig", run({{100, 1, 1}, {250, 0, 0}}, 1000), {EV_UNDO});
  expect("beide, rechts 80 ms später = Rückgängig, kein Punkt",
         run({{100, 1, 0}, {180, 1, 1}, {300, 0, 1}, {340, 0, 0}}, 1000), {EV_UNDO});
  expect("beide, links zuerst losgelassen und rechts noch gehalten",
         run({{100, 0, 1}, {120, 1, 1}, {200, 0, 1}, {600, 0, 0}}, 1000), {EV_UNDO});
  expect("beide 2 s = Hinweis + Wiederholen",
         run({{100, 1, 1}, {2100, 0, 0}}, 3000), {EV_HINT_REDO, EV_REDO});
  expect("beide 7 s = Kopplung zurücksetzen (kein Wiederholen)",
         run({{100, 1, 1}, {7100, 0, 0}}, 8000), {EV_HINT_REDO, EV_PAIR});
  expect("eine Taste 4 s = Status, kein Punkt", run({{100, 1, 0}, {4100, 0, 0}}, 5000), {EV_STATUS});
  {
    Gesture g;
    g.preset(0, true, false);   // Weckdruck schon gedrückt beim Start
    expect("Weckdruck: schon gedrückt beim Start, kurz danach los",
           run({{0, 1, 0}, {30, 0, 0}}, 500, g), {EV_LEFT});
  }
  {
    Gesture g;
    g.preset(0, true, false);
    g.lockUntilReleased(true, false);  // klemmende Taste
    expect("gesperrte Taste zählt nicht, auch nicht als Doppeldruck",
           run({{0, 1, 0}, {500, 1, 1}, {600, 1, 0}, {2000, 0, 0}, {2300, 1, 0}, {2400, 0, 0}}, 3000, g),
           {EV_RIGHT, EV_LEFT});
  }
  printf("\n%d von %d Tests bestanden\n", total - fails, total);
  return fails ? 1 : 0;
}
