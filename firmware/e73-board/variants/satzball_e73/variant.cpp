#include "variant.h"
#include "wiring_constants.h"
#include "wiring_digital.h"
#include "nrf.h"

// Arduino-Pin -> nRF-Pin (P1.xx = 32 + xx). Nur Pads am Modulrand.
const uint32_t g_ADigitalPinMap[] =
{
    28, // D0  P0.28  Pad 4   Taste OBEN
    45, // D1  P1.13  Pad 6   Taste UNTEN
     2, // D2  P0.02  Pad 7   LED
    43, // D3  P1.11  Pad 1   TX
    42, // D4  P1.10  Pad 2   RX
     3, // D5  P0.03  Pad 3
    29, // D6  P0.29  Pad 8
    31, // D7  P0.31  Pad 9
    30, // D8  P0.30  Pad 10
     5, // D9  P0.05  Pad 15
    41, // D10 P1.09  Pad 17
    13, // D11 P0.13  Pad 33
    24, // D12 P0.24  Pad 35
     9, // D13 P0.09  Pad 41
    10, // D14 P0.10  Pad 43
};

void initVariant()
{
    pinMode(PIN_LED, OUTPUT);
    digitalWrite(PIN_LED, LOW);
}
