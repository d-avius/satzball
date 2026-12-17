// Board-Definition: Ebyte E73-2G4M08S1C (nRF52840) frei verdrahtet in der
// Satzball-Fernbedienung. Kein USB, kein 32-kHz-Quarz, kein Bootloader.
// Pinnummern unten = Arduino-Pins; dahinter der nRF-Pin und die Nummer des
// Lötpads am Modul (Halblöcher am Rand, siehe hardware/e73/).
#ifndef _SATZBALL_E73_H_
#define _SATZBALL_E73_H_

#define VARIANT_MCK       (64000000ul)

// Das Modul hat keinen 32,768-kHz-Quarz: interner RC-Oszillator, den die
// SoftDevice regelmäßig nachkalibriert.
#define USE_LFRC

#include "WVariant.h"

#ifdef __cplusplus
extern "C"
{
#endif

#define PINS_COUNT              (15)
#define NUM_DIGITAL_PINS        (15)
#define NUM_ANALOG_INPUTS       (6)
#define NUM_ANALOG_OUTPUTS      (0)

// Eine einzelne LED (Anode über Vorwiderstand an D2, Kathode an GND).
#define PIN_LED                 (2)
#define LED_BUILTIN             PIN_LED
#define LED_RED                 PIN_LED
#define LED_GREEN               PIN_LED
#define LED_BLUE                PIN_LED
#define LED_STATE_ON            (1)
#define LED_PWR                 (PINS_COUNT)
#define PIN_NEOPIXEL            (PINS_COUNT)
#define NEOPIXEL_NUM            (0)
#define PIN_BUTTON1             (PINS_COUNT)

static const uint8_t D0  = 0;   // P0.28  Pad 4   Taste OBEN
static const uint8_t D1  = 1;   // P1.13  Pad 6   Taste UNTEN
static const uint8_t D2  = 2;   // P0.02  Pad 7   LED
static const uint8_t D3  = 3;   // P1.11  Pad 1   TX (Debug)
static const uint8_t D4  = 4;   // P1.10  Pad 2   RX
static const uint8_t D5  = 5;   // P0.03  Pad 3
static const uint8_t D6  = 6;   // P0.29  Pad 8
static const uint8_t D7  = 7;   // P0.31  Pad 9
static const uint8_t D8  = 8;   // P0.30  Pad 10
static const uint8_t D9  = 9;   // P0.05  Pad 15
static const uint8_t D10 = 10;  // P1.09  Pad 17
static const uint8_t D11 = 11;  // P0.13  Pad 33
static const uint8_t D12 = 12;  // P0.24  Pad 35
static const uint8_t D13 = 13;  // P0.09  Pad 41 (NFC1)
static const uint8_t D14 = 14;  // P0.10  Pad 43 (NFC2)

#define PIN_A0                  (2)   // P0.02 AIN0
#define PIN_A1                  (5)   // P0.03 AIN1
#define PIN_A2                  (0)   // P0.28 AIN4
#define PIN_A3                  (6)   // P0.29 AIN5
#define PIN_A4                  (8)   // P0.30 AIN6
#define PIN_A5                  (7)   // P0.31 AIN7
static const uint8_t A0 = PIN_A0;
static const uint8_t A1 = PIN_A1;
static const uint8_t A2 = PIN_A2;
static const uint8_t A3 = PIN_A3;
static const uint8_t A4 = PIN_A4;
static const uint8_t A5 = PIN_A5;
#define ADC_RESOLUTION          (12)

#define PIN_NFC1                (13)
#define PIN_NFC2                (14)

// Serial1 für Debug-Ausgaben über einen USB-UART-Adapter (3,3 V!).
#define PIN_SERIAL1_RX          (4)
#define PIN_SERIAL1_TX          (3)

// SPI/I2C werden nicht benutzt; Pins nur, damit Bibliotheken kompilieren.
#define SPI_INTERFACES_COUNT    (1)
#define PIN_SPI_MISO            (9)
#define PIN_SPI_MOSI            (10)
#define PIN_SPI_SCK             (11)
static const uint8_t SS   = 12;
static const uint8_t MOSI = PIN_SPI_MOSI;
static const uint8_t MISO = PIN_SPI_MISO;
static const uint8_t SCK  = PIN_SPI_SCK;

#define WIRE_INTERFACES_COUNT   (1)
#define PIN_WIRE_SDA            (6)
#define PIN_WIRE_SCL            (7)
static const uint8_t SDA = PIN_WIRE_SDA;
static const uint8_t SCL = PIN_WIRE_SCL;

#ifdef __cplusplus
}
#endif

#endif
