# Phase 1 shopping list

Phase 1 tests the display path and the shell fit with off-the-shelf parts.
Prices are in euros for delivery to Spain, checked on 2026-12-13.
Prices marked "est." come from USD listings or from listings for similar parts.

## Display path

| Part | Pick | Price | Notes |
|---|---|---|---|
| USB-C to HDMI adapter with PD pass-through | [UGREEN Revodok 105](https://eu.ugreen.com/es-es/products/ugreen-revodok-5-in-1-usb-c-hub-4k-hdmi-pd-100w) | €17 | 95 W pass-through. Also tests whether the M55 outputs video. |
| 4" 720x720 HDMI touch panel | VIEWE 4" square, AliExpress | €30 est. | USB-C touch. Reported at $33 by [CNX Software](https://www.cnx-software.com/2025/10/12/4-inch-square-hdmi-displays-with-usb-touchscreen/). |
| Alternative panel | [Waveshare 4inch HDMI LCD (C)](https://www.waveshare.com/4inch-HDMI-LCD-C.htm) | €63 to €66 | Optically bonded. EU stock on eBay.de and elektronicavoorjou.nl. |
| Short HDMI cable and USB-C cable | Any | €8 est. | Flat or right-angle cables fit in a test shell. |

## Controls bench test

| Part | Pick | Price | Notes |
|---|---|---|---|
| Microcontroller board | [Raspberry Pi Pico 2](https://www.ldlc.com/es-es/ficha/PB00654464.html) | €8 | RP2350. Firmware test before the custom PCB. |
| 3DS circle pads, x2 | Full assembly with ribbon cable, AliExpress | €8 est. | Buy full assemblies, not caps. [iFixit EU](https://www.ifixit.com/en-eu/products/nintendo-3ds-circle-pad-control-board-assembly) sells one at €15.95 if AliExpress quality is poor. |
| Lid sensor | Digital Hall switch and a small neodymium magnet | €3 est. | |

## Lid and hinge

| Part | Pick | Price | Notes |
|---|---|---|---|
| Friction hinges, x2 | 18 x 28.5 x 8 mm 360° friction hinge, 2-pack | €9 est. | Listed at $9.49 on [Newegg](https://www.newegg.com/p/2YN-00A1-01FV1). Check torque against the phone weight. |
| Magnet rings | MagSafe conversion magnet ring, 2-pack | €15 est. | One ring faces the phone, one faces outward for accessories. Magnet rings, not plain steel rings, so Qi2 alignment still works. |
| Fit test prints | PETG, local print service | €20 est. | Lid, hinge mounts, and slab base for the M55. |

## Totals

| Option | Total |
|---|---|
| VIEWE panel, AliExpress circle pads | about €118 |
| Waveshare panel, iFixit circle pads | about €175 |

The budget of $150 is about €130, so the VIEWE option fits.

## Not in this phase

- S25 Ultra. The M55 can still test the adapter. If the M55 has no video output, the display test waits for the S25 Ultra.
- Membrane domes, Hall-effect triggers, and button parts. They come with the controls PCB in Phase 3.
