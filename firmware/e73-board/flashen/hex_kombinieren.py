#!/usr/bin/env python3
"""Baut eine komplette Firmware-Datei für das E73-Modul: SoftDevice + Programm.

Das Modul hat keinen Bootloader. Die Arduino-IDE liefert nur das Programm
(Startadresse 0x27000); davor gehört der Bluetooth-Stack S140 7.3.0 (MBR +
SoftDevice, 0x0 bis 0x26FFF). Den nehmen wir aus der Bootloader-Datei, die
mit "Seeed nRF52 Boards" ohnehin installiert ist, und lassen deren
Bootloader-Teil weg.

    python3 hex_kombinieren.py <Seeed-Bootloader.hex> <Programm.hex> <Ausgabe.hex>

Seeed-Bootloader.hex liegt im Core-Ordner unter
  bootloader/Seeed_XIAO_nRF52840/Seeed_XIAO_nRF52840_bootloader-0.6.2_s140_7.3.0.hex
Programm.hex: Arduino-IDE, Sketch > Kompilierte Binärdatei exportieren
(Board "Satzball E73"), Datei satzball-remote.ino.hex.

Zusätzlich wird UICR.APPROTECT auf "HwDisabled" gesetzt. Ältere Chips
bleiben damit für den Programmer offen; neuere sperren nach jedem Neustart
trotzdem wieder (dann entsperrt pyOCD mit auto_unlock).
Nur Python-Standardbibliothek.
"""
import sys

SD_ENDE = 0x27000          # Programm beginnt hier (nrf52840_s140_v7.ld)
UICR_APPROTECT = 0x10001208


def lesen(datei):
    """Intel-HEX -> {adresse: byte}"""
    daten, basis = {}, 0
    for nr, zeile in enumerate(open(datei), 1):
        zeile = zeile.strip()
        if not zeile:
            continue
        if zeile[0] != ':':
            raise SystemExit(f'{datei}:{nr}: keine Intel-HEX-Zeile')
        b = bytes.fromhex(zeile[1:])
        if sum(b) & 0xFF:
            raise SystemExit(f'{datei}:{nr}: Prüfsumme falsch')
        n, adr, typ, nutz = b[0], (b[1] << 8) | b[2], b[3], b[4:4 + b[0]]
        if typ == 0:
            for i, x in enumerate(nutz):
                daten[basis + adr + i] = x
        elif typ == 1:
            break
        elif typ == 2:
            basis = int.from_bytes(nutz, 'big') << 4
        elif typ == 4:
            basis = int.from_bytes(nutz, 'big') << 16
    return daten


def schreiben(daten, datei):
    def rec(typ, adr, nutz):
        b = bytes([len(nutz), (adr >> 8) & 0xFF, adr & 0xFF, typ]) + bytes(nutz)
        return ':' + (b + bytes([(-sum(b)) & 0xFF])).hex().upper() + '\n'
    out, oben = [], None
    adressen = sorted(daten)
    i = 0
    while i < len(adressen):
        a = adressen[i]
        if a >> 16 != oben:
            oben = a >> 16
            out.append(rec(4, 0, oben.to_bytes(2, 'big')))
        blk = [daten[a]]
        while (i + len(blk) < len(adressen) and len(blk) < 16
               and adressen[i + len(blk)] == a + len(blk)
               and (a + len(blk)) >> 16 == oben):
            blk.append(daten[a + len(blk)])
        out.append(rec(0, a & 0xFFFF, blk))
        i += len(blk)
    out.append(':00000001FF\n')
    open(datei, 'w').writelines(out)


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    boot, prog, aus = sys.argv[1:]
    sd = {a: v for a, v in lesen(boot).items() if a < SD_ENDE}
    if len(sd) < 0x20000:
        raise SystemExit('In der Bootloader-Datei steckt kein SoftDevice (zu wenig Daten unter 0x27000).')
    app = lesen(prog)
    if not app or min(app) < SD_ENDE or max(app) >= 0x100000:
        raise SystemExit('Programm liegt nicht ab 0x27000 im Flash: falsches Board gewählt?')
    alles = dict(sd)
    alles.update(app)
    for i, x in enumerate((0x5A, 0, 0, 0)):
        alles[UICR_APPROTECT + i] = x
    schreiben(alles, aus)
    print(f'SoftDevice {len(sd) / 1024:.0f} KB + Programm {len(app) / 1024:.0f} KB -> {aus}')


if __name__ == '__main__':
    main()
