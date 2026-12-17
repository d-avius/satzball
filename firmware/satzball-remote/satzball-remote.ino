// Satzball-Fernbedienung – Einstieg für die Arduino-IDE.
// Die eigentliche Firmware steht in remote.cpp, Einstellungen in config.h.
// Board: "Seeed XIAO nRF52840" aus dem Paket "Seeed nRF52 Boards" (nicht mbed).

void remoteSetup();
void remoteLoop();

void setup() { remoteSetup(); }
void loop()  { remoteLoop(); }
