# Baldur design

## Decisions

| Topic | Decision | Notes |
|---|---|---|
| Phone for fit tests | Galaxy M55 | Close in size to the S25 Ultra. Used for hinge, lid, and grip prints. |
| Phone for the working build | Galaxy S25 Ultra | Has USB-C DisplayPort output. Shell is sized for it later. |
| Phone mount | Qi2 magnet case on the phone, magnet ring in the lid | The S25 line has no magnets in the phone. |
| Bottom screen | 4" 720x720 square IPS with capacitive touch | Thor uses 3.92" 1080x1240. |
| Video path | USB-C DisplayPort Alt Mode from the phone | The phone sees a real second display. |
| Controls link | USB 2.0 on the same cable | USB 2.0 data lines stay free next to the DisplayPort lanes. |
| Power (MVP) | USB-C pass-through port on the base | A wall charger powers the base and charges the phone. With no charger, the phone powers the base. |
| Power (later) | Battery in the base that extends the phone battery | Not in the MVP. |
| Cable to phone | Spring-loaded USB-C plug on a slider in the lid edge | Fallback: short right-angle cable. |
| Control layout | Thor-style asymmetric | Left: stick above D-pad. Right: face buttons above stick. |
| Shoulders | Stacked L1/R1 over analog L2/R2, modeled on the mcon | Hall-effect triggers. |
| Trigger stops | Switch to shorten L2/R2 travel, like the 8BitDo Ultimate 2C | Not in the MVP. |
| Sticks | 3DS circle pads, sunk below the base top surface | Thinner than Hall sticks. Fallback: mcon-style Hall sticks in sunken wells. |
| Hinge | Off-the-shelf friction (torque) hinge with printed mounts | Holds any angle. Size it to hold a 218 g phone at full open. |
| Grips | Flat slab in v1 | Pocketability first, then comfort. Fold-out grips like the mcon are a later option. |
| Lid closed | Hall sensor in the base, magnet in the lid | Sleep the bottom screen and send a pause key. |
| Closed thickness | 21.5 mm target, 25 mm limit | 9.5 mm base, 10 mm case body, 2 mm lid. The camera bump sits in the lid cutout. Needs the Phase 4 display PCB. |
| Buttons | Membrane domes for the D-pad and face buttons | Thinnest option. |
| Extra buttons | Start, Select, Home | Home sits under the bottom screen, like the Thor menu button. |
| LEDs | One power LED, as on the mcon | The mcon's Bluetooth LED is not needed over USB. |
| Lid | Thin plate with a camera cutout and a magnet ring that works on both faces | Other MagSafe accessories stick to the lid's back. A second ring on the base bottom lets the base mount too. |
| Material | PETG (FDM) for fit tests, MJF PA12 nylon for the v1 shell | Nylon holds 1 to 1.2 mm walls and hinge screws. Resin is smoother but brittle. Ask the shop if it has MJF; if not, use tough resin. |
| Firmware | Rust with Embassy on the RP2350 | Embassy has RP2350 and USB HID support. |
| Budget | Under $150 for the first working prototype, phone not included | v1 uses the off-the-shelf display path. The custom display PCB waits. |
| CAD | build123d, FreeCAD for fit checks | |
| Printing | Local print service | |

## Dimensions

| Device | H x W x D (mm) | Weight |
|---|---|---|
| Galaxy M55 | 163.9 x 76.5 x 7.8 | 180 g |
| Galaxy S25 | 146.9 x 70.5 x 7.2 | 162 g |
| Galaxy S25 Ultra | 162.8 x 77.6 x 8.2 | 218 g |

The M55 in J.P.'s MagSafe case measures 167 x 78 mm, with the USB-C port centered on the short edge.
The case body is 10 mm thick, and the camera bump adds 1 mm or less.
Measure the S25 Ultra case when it arrives.

With the phone in landscape, the base is about 166 x 81 mm if it matches the phone footprint.
A 4" square panel takes about 72 mm of that 81 mm height.
That leaves about 45 x 81 mm on each side for controls.

## Architecture

The phone is the USB host and the DisplayPort source.
The base acts like a small USB-C dock.

1. The phone connects to the base through the USB-C plug in the lid.
2. A flex cable carries the USB-C signals through the hinge to the base board.
3. A USB-C PD controller in the base negotiates DisplayPort Alt Mode with the phone.
4. A DisplayPort to MIPI DSI bridge drives the 4" panel.
5. The USB 2.0 lines go to a small USB hub.
6. A microcontroller on the hub reports the buttons, sticks, and triggers as a USB HID gamepad.
7. The panel's touch controller reports through the same microcontroller, or as its own USB device.
8. The pass-through port feeds the PD controller, which then supplies power to the phone.

Candidate parts, not yet checked against datasheets:

- DisplayPort to MIPI bridge: Lontium LT7911D, used in portable monitors.
- PD controller with Alt Mode: TI TPS65987 or Infineon CCG family.
- USB hub: CH334 or FE1.1s.
- Microcontroller: RP2350 for USB HID and analog inputs.
- Sticks: 3DS circle pad modules (potentiometer type, ribbon cable). Sold by iFixit and Handheld Legend.
- Triggers: Hall-effect sensors, as in the mcon.
- Lid sensor: digital Hall switch.

## Phases

1. Validate the software path with off-the-shelf parts: S25 Ultra, a USB-C to HDMI adapter with PD pass-through, and a 4" 720x720 HDMI touch module. Test Azahar and the dual-screen melonDS fork.
2. Print lid, hinge, and grip shells for the M55 with no electronics. Check the magnet hold, hinge friction, and closed thickness.
3. Build a controls PCB in LibrePCB: RP2350, hub, sticks, buttons, triggers. Keep the off-the-shelf display path.
4. Build the integrated display PCB: PD controller, DisplayPort bridge, panel connector.
5. Resize the shell for the S25 Ultra. Add the battery extender and trigger stops.

## Open questions

- Does the M55 output video over USB-C? It is believed to have a USB 2.0 port with no DisplayPort. Test with any USB-C to HDMI adapter.
- On Samsung, with DeX off, do Azahar and melonDS draw to the external display, or does the phone mirror?
- Does Android send touches from a USB touchscreen to the second display, or to the phone screen? If it picks the phone screen, a companion app can inject touches on display 2 with an accessibility service (`GestureDescription.Builder.setDisplayId`, Android 11+).
- What is the 3DS circle pad pinout, ribbon pitch, and module height? Buy two and measure before the controls PCB. They are not Hall-effect, so they can drift as they wear.
- Which pause key works in both Azahar and melonDS? Check their default hotkey maps.
- Does a Qi2 charger still charge the phone through the lid plate and its ring? Test with a printed plate and spare ring.
- With the phone in landscape, the USB-C port sits about 83 mm from the magnet ring center. The lid needs a stiff rail out to that edge for the plug slider.
- How much shear force does the Qi2 ring hold with a 218 g phone at full open angle? The S Pen area on the S25 Ultra weakens the hold.
- Where does the plug slider sit so it fits both the M55 and S25 Ultra port positions?
- Does the bottom screen turn off when the lid is closed? A Hall sensor and lid magnet can detect it.
