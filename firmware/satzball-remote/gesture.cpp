#include "gesture.h"

void Gesture::preset(uint32_t now, bool left, bool right) {
  const bool v[2] = {left, right};
  for (int i = 0; i < 2; i++) {
    stable[i] = lastRaw[i] = v[i];
    rawSince[i] = now;
  }
}

void Gesture::lockUntilReleased(bool left, bool right) {
  if (left) locked[0] = true;
  if (right) locked[1] = true;
}

GestureEvent Gesture::update(uint32_t now, bool rawLeft, bool rawRight) {
  const bool raw[2] = {rawLeft, rawRight};
  bool eff[2];
  for (int i = 0; i < 2; i++) {
    if (raw[i] != lastRaw[i]) {
      lastRaw[i] = raw[i];
      rawSince[i] = now;
    }
    if (raw[i] != stable[i] && (uint32_t)(now - rawSince[i]) >= cfg.debounceMs) {
      stable[i] = raw[i];
    }
    if (locked[i] && !stable[i]) locked[i] = false;
    eff[i] = stable[i] && !locked[i];
  }

  const bool any = eff[0] || eff[1];
  const bool both = eff[0] && eff[1];

  if (!active) {
    if (!any) return EV_NONE;
    active = true;
    sawBoth = false;
    sawMask[0] = sawMask[1] = false;
    startMs = now;
    bothMs = 0;
    hintSent = false;
    consumed = false;
  }

  if (eff[0]) sawMask[0] = true;
  if (eff[1]) sawMask[1] = true;
  if (both && !sawBoth) {
    sawBoth = true;
    bothMs = now;
  }

  if (any) {
    if (consumed) return EV_NONE;
    if (sawBoth) {
      if (both) {
        const uint32_t d = now - bothMs;
        if (d >= cfg.pairMs) {
          consumed = true;
          return EV_PAIR;
        }
        if (d >= cfg.redoMs && !hintSent) {
          hintSent = true;
          return EV_HINT_REDO;
        }
      }
    } else if ((uint32_t)(now - startMs) >= cfg.statusMs) {
      consumed = true;
      return EV_STATUS;
    }
    return EV_NONE;
  }

  // Beide Tasten losgelassen: Geste auswerten.
  active = false;
  if (consumed) return EV_NONE;
  if (sawBoth) return hintSent ? EV_REDO : EV_UNDO;
  return sawMask[0] ? EV_LEFT : EV_RIGHT;
}
