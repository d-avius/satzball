# Firmware für die Variante E73 (Ebyte E73-2G4M08S1C)

Dieselbe Firmware wie für den XIAO (`../satzball-remote`), nur mit einer eigenen Board-Definition. Unterschiede, die die Firmware über `SATZBALL_E73` berücksichtigt:

| | XIAO | E73 |
|---|---|---|
| Tasten | D7 (P1.12) / D8 (P1.13) | **Pad 4 (P0.28)** / **Pad 6 (P1.13)**; im flachen Clip-Gehäuse vertauscht (`PLATINE_GEDREHT` in `config.h`, Vorgabe 1) |
| LED | RGB, Farben | **eine LED an Pad 7 (P0.02)**: Farben werden zu Blinkmustern (siehe unten) |
| 32-kHz-Takt | Quarz | interner RC-Oszillator (Modul hat keinen Quarz) |
| Versorgung | Zelle über Schottky-Diode | Zelle direkt: Schwellen 2,55 V (Warnung) / 2,15 V (aus) |
| Bootloader / USB | UF2 über USB | keiner, Aufspielen per **SWD** |
| Debug-Ausgaben | USB-Seriell | Serial1, TX an **Pad 1** (P1.11), 115200 Baud, 3,3-V-USB-UART-Adapter |

**LED-Muster (einfarbig):** 1 kurzer Blitz = Taste gesendet, 2 Blitze = gesendet, aber Zelle bald leer. Status (eine Taste 3 s halten): 3 / 2 / 1 Blinker = Zelle voll / halb / fast leer, danach ein langes Leuchten = verbunden bzw. 5 schnelle = sucht. Alle 3 s ein kurzer Blitz = sucht ein Tablet. Beide 6 s halten: 6 Blinker = Kopplungen gelöscht.

## Schnellweg: fertige Datei aufspielen

In den Projektdateien liegt **`firmware/satzball-e73-komplett.hex`** (Bluetooth-Stack S140 7.3.0 + Firmware in einer Datei). Damit braucht man die Arduino-IDE nicht. Für das flache Clip-Gehäuse (`hardware/e73/clip-flach`) stattdessen **`firmware/satzball-e73-clip-flach.hex`** nehmen, dort sind die beiden Tasten vertauscht.

### 1. Raspberry Pi Pico zum Programmer machen (einmalig)

1. Von <https://github.com/raspberrypi/debugprobe/releases> die Datei **`debugprobe_on_pico.uf2`** laden (beim Pico 2: `debugprobe_on_pico2.uf2`).
2. Am Pico **BOOTSEL** gedrückt halten, per USB einstecken, die Datei auf das Laufwerk `RPI-RP2` ziehen.

### 2. Verbinden

| Pico | Modul |
|---|---|
| GP2 (Pin 4) | SWDCLK, Pad 39 |
| GP3 (Pin 5) | SWDIO, Pad 37 |
| GND (Pin 3) | GND (Minus-Lasche oder Pad 21) |
| 3V3 OUT (Pin 36) | VDD (Plus-Lasche oder Pad 19), **nur wenn keine Zelle drin ist** |

**Nie Zelle und Pico-3V3 gleichzeitig:** Der Pico würde die Knopfzelle laden, und das darf man bei Lithium-Knopfzellen nicht. Also entweder Zelle raus und 3V3 anschließen, oder Zelle drin und die 3V3-Leitung weglassen (dann nur GND, SWDIO, SWDCLK).

### 3. Aufspielen mit pyOCD

```sh
pip install pyocd
pyocd flash -t nrf52840 -O auto_unlock=true satzball-e73-komplett.hex
```

Neuere nRF52840 haben den Ausleseschutz (APPROTECT) nach jedem Neustart aktiv. `auto_unlock` löscht dann den ganzen Chip und entsperrt ihn; das ist gewollt und passiert bei jedem Update wieder. Dabei gehen die gespeicherten Kopplungen verloren: **nach einem Update am Tablet die alte „Satzball“ entfernen und neu koppeln.**

Danach den Pico abziehen (oder `pyocd reset -t nrf52840`). Die LED blitzt alle 3 s: Das Modul sucht ein Tablet. Koppeln wie in [`../README.md`](../README.md#koppeln).

Klappt es nicht: Kabel kurz halten (unter 15 cm), GND prüfen, SWDIO/SWDCLK nicht vertauscht? `pyocd list` muss den Pico als „CMSIS-DAP“ zeigen.

## Selbst bauen (Arduino-IDE)

1. **„Seeed nRF52 Boards“** wie in [`../README.md`](../README.md) installieren (Version 1.1.13 getestet).
2. Den Core-Ordner öffnen:
   - Windows: `%LOCALAPPDATA%\Arduino15\packages\Seeeduino\hardware\nrf52\1.1.13\`
   - macOS: `~/Library/Arduino15/packages/Seeeduino/hardware/nrf52/1.1.13/`
   - Linux: `~/.arduino15/packages/Seeeduino/hardware/nrf52/1.1.13/`
3. Dorthin kopieren: `boards.local.txt` aus diesem Ordner und den Ordner `variants/satzball_e73` (nach `variants/`). Arduino-IDE neu starten.
4. Board **„Satzball E73 (nRF52840, SWD, ohne Bootloader)“** wählen, `satzball-remote.ino` öffnen, **Sketch › Kompilierte Binärdatei exportieren**. Im Sketch-Ordner entsteht `build/…/satzball-remote.ino.hex`.
5. Bluetooth-Stack und Programm zu einer Datei zusammenfügen (nur Python, keine Zusatzpakete):

   ```sh
   python3 flashen/hex_kombinieren.py \
     "<Core-Ordner>/bootloader/Seeed_XIAO_nRF52840/Seeed_XIAO_nRF52840_bootloader-0.6.2_s140_7.3.0.hex" \
     "<Sketch-Ordner>/build/Seeeduino.nrf52.satzball_e73/satzball-remote.ino.hex" \
     satzball-e73-komplett.hex
   ```

   Das Skript nimmt aus der Bootloader-Datei des Cores nur den Bluetooth-Stack (MBR + SoftDevice bis 0x27000) und lässt den Bootloader weg.
6. Aufspielen wie oben.

„Hochladen“ in der IDE geht für dieses Board nicht (kein Bootloader); immer über Export und pyOCD.

Bei einem Update des Cores über den Boardverwalter verschwinden die zwei kopierten Dateien wieder; dann Schritt 3 wiederholen.

Getestet: kompiliert mit Seeed nRF52 Boards 1.1.13 für beide Boards (E73: 121 KB Flash, 15 KB RAM), Host-Test der Gesten grün. Auf echter E73-Hardware noch nicht ausprobiert.
