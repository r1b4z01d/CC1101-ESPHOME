"""Parametric case for a D1 Mini ESP32 (MH-ET Live MiniKit) + CC1101 SMA module.

Run:  python case.py            (needs: pip install cadquery)
Coordinates: x=0 is the inside face of the USB wall, y is centred, z=0 is the inside floor.
All dimensions in mm.
"""
import sys
import cadquery as cq
from cadquery import exporters

# ---------------- parameters ----------------
WALL = 2.0
FLOOR = 2.0
LID_T = 2.0
L = 78.0            # interior length
W = 34.0            # interior width (wider than the ESP32 so the lid lip clears its header pins)
CORNER_R = 3.0

# ESP32 D1 mini (chip side up, USB-C at x=0)
ESP_L, ESP_W, PCB_T = 39.2, 31.2, 1.6   # board is 39 x 31 per the seller dimension drawing
RESET_X, RESET_D = 2.7, 3.0             # side reset button: distance from USB edge, poke-hole diameter
ESP_X0 = 0.3
ESP_Z = 4.0                      # underside of PCB above floor (room for solder joints)
USB_W, USB_H = 13.0, 8.0         # opening sized for the cable plug overmould
USB_AXIS = ESP_Z + PCB_T + 1.6   # USB-C centre height
CAN_TOP = ESP_Z + PCB_T + 3.1    # top of the WROOM shield can

# CC1101 module (mounted component side DOWN, header pins UP, SMA through end wall)
CC_L, CC_W = 28.0, 15.0          # confirmed by the seller dimension drawing
SMA_FLANGE = 2.2                 # connector body between PCB edge and wall
SMA_Z = 6.0                      # SMA axis height = middle of the PCB
SMA_R = 3.4                      # slot radius for the 6.35 mm thread
CC_X1 = L - SMA_FLANGE           # PCB edge at the SMA end
CC_X0 = CC_X1 - CC_L
CC_ZB = SMA_Z - PCB_T / 2
CC_ZT = SMA_Z + PCB_T / 2

LIP_T, LIP_D, LIP_GAP = 1.6, 4.0, 0.2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def make_body(H):
    outer = (cq.Workplane("XY").box(L + 2 * WALL, W + 2 * WALL, H + FLOOR, centered=(True, True, False))
             .translate((L / 2, 0, -FLOOR)).edges("|Z").fillet(CORNER_R))
    inner = (cq.Workplane("XY").box(L, W, H + 1, centered=(True, True, False))
             .translate((L / 2, 0, 0)).edges("|Z").fillet(CORNER_R - WALL + 0.01))
    b = outer.cut(inner)
    # ESP32 support rails + end stops
    for s in (1, -1):
        b = b.union(box(8, 36, s * 6.5 - 1, s * 6.5 + 1, -0.01, ESP_Z))
        b = b.union(box(ESP_X0 + ESP_L + 0.4, ESP_X0 + ESP_L + 2.4, s * 11 - 2, s * 11 + 2, -0.01, ESP_Z + PCB_T + 2))
    # ESP32 side guide ribs (beside the PCB edge, not under it)
    for s in (1, -1):
        for xa in (7.0, 33.0):
            ya, yb = sorted((s * (ESP_W / 2 + 0.2), s * (W / 2 + 0.01)))
            b = b.union(box(xa, xa + 4, ya, yb, -0.01, ESP_Z + PCB_T + 1))
    # CC1101 cradle: ledges, side guides, rear stop
    cx0 = CC_X0 - 0.3
    for s in (1, -1):
        ya, yb = sorted((s * (CC_W / 2 - 0.9), s * (CC_W / 2 + 0.2)))
        b = b.union(box(cx0, L - 3, ya, yb, -0.01, CC_ZB))
        ya, yb = sorted((s * (CC_W / 2 + 0.2), s * (CC_W / 2 + 2.2)))
        b = b.union(box(cx0 - 1.6, L - 11, ya, yb, -0.01, CC_ZT + 1.5))
    b = b.union(box(cx0 - 1.6, cx0, -(CC_W / 2 + 2.2), CC_W / 2 + 2.2, -0.01, CC_ZT))
    # paperclip hole for the side reset button (on the +y wall, next to the USB end)
    b = b.cut(cq.Workplane("XZ").center(ESP_X0 + RESET_X, ESP_Z + PCB_T + 0.8).circle(RESET_D / 2)
              .extrude(-(WALL + 2)).translate((0, W / 2 - 1, 0)))
    # USB-C window
    b = b.cut(box(-WALL - 1, 1, -USB_W / 2, USB_W / 2, USB_AXIS - USB_H / 2, USB_AXIS + USB_H / 2))
    # SMA U-slot (open to the top so the module drops straight in)
    b = b.cut(cq.Workplane("YZ").center(0, SMA_Z).circle(SMA_R).extrude(WALL + 2).translate((L - 1, 0, 0)))
    b = b.cut(box(L - 1, L + WALL + 1, -SMA_R, SMA_R, SMA_Z, H + 1))
    # lid detent grooves + pry notch
    for s in (1, -1):
        b = b.cut(cq.Workplane("YZ").center(s * W / 2, H - 2).circle(0.65).extrude(15).translate((L / 2 - 7.5, 0, 0)))
    b = b.cut(box(10, 22, W / 2 + WALL - 1.0, W / 2 + WALL + 1, H - 1.5, H + 1))
    return b


def make_lid(H):
    plate = (cq.Workplane("XY").box(L + 2 * WALL, W + 2 * WALL, LID_T, centered=(True, True, False))
             .translate((L / 2, 0, H)).edges("|Z").fillet(CORNER_R))
    g = LIP_GAP
    lo = (cq.Workplane("XY").box(L - 2 * g, W - 2 * g, LIP_D + 0.01, centered=(True, True, False))
          .translate((L / 2, 0, H - LIP_D)).edges("|Z").fillet(CORNER_R - WALL - g + 0.01))
    li = (cq.Workplane("XY").box(L - 2 * g - 2 * LIP_T, W - 2 * g - 2 * LIP_T, LIP_D + 2, centered=(True, True, False))
          .translate((L / 2, 0, H - LIP_D - 1)))
    lid = plate.union(lo.cut(li))
    # detent ridges
    for s in (1, -1):
        r = cq.Workplane("YZ").center(s * (W / 2 - g), H - 2).circle(0.5).extrude(14).translate((L / 2 - 7, 0, 0))
        lid = lid.union(r)
    # tongue that closes the SMA slot
    lid = lid.union(box(L + 0.01, L + WALL, -SMA_R + 0.2, SMA_R - 0.2, SMA_Z + SMA_R + 0.3, H + 0.01))
    # hold-down posts: ESP32 shield can, CC1101 PCB
    lid = lid.union(cq.Workplane("XY").circle(2.5).extrude(H - (CAN_TOP + 0.4) + 0.01)
                    .translate((ESP_X0 + ESP_L - 15.5, 0, CAN_TOP + 0.4)))
    lid = lid.union(cq.Workplane("XY").circle(2.0).extrude(H - (CC_ZT + 0.3) + 0.01)
                    .translate((CC_X1 - 14, 0, CC_ZT + 0.3)))
    return lid


def mock_boards():
    """Rough stand-ins for the two boards, used for the fit check and preview."""
    e = box(ESP_X0, ESP_X0 + ESP_L, -ESP_W / 2, ESP_W / 2, ESP_Z, ESP_Z + PCB_T)
    e = e.union(box(ESP_X0 - 2.2, ESP_X0 + 6.4, -4.5, 4.5, ESP_Z + PCB_T, ESP_Z + PCB_T + 3.3))      # USB-C
    e = e.union(box(ESP_X0 + ESP_L - 24.5, ESP_X0 + ESP_L - 6.5, -8, 8, ESP_Z + PCB_T, CAN_TOP))      # can
    for s in (1, -1):                                                                                # headers
        ya, yb = sorted((s * 10.1, s * 15.3))
        e = e.union(box(ESP_X0 + 6, ESP_X0 + 32, ya, yb, ESP_Z - 2.0, ESP_Z + PCB_T + 2.5))   # plastic + solder
        ya, yb = sorted((s * 11.0, s * 14.4))
        e = e.union(box(ESP_X0 + 6, ESP_X0 + 32, ya, yb, ESP_Z + PCB_T, ESP_Z + PCB_T + 8.5))  # pins
    c = box(CC_X0, CC_X1, -CC_W / 2, CC_W / 2, CC_ZB, CC_ZT)
    c = c.union(box(CC_X1 - 0.01, L, -3.2, 3.2, SMA_Z - 3.2, SMA_Z + 3.2))                            # SMA body
    c = c.union(cq.Workplane("YZ").center(0, SMA_Z).circle(3.175).extrude(8).translate((L, 0, 0)))   # thread
    c = c.union(box(CC_X0 + 0.3, CC_X0 + 5.4, -5.1, 5.1, CC_ZT, CC_ZT + 8.5))                         # header up
    c = c.union(box(CC_X0 + 8, CC_X1 - 4, -5.5, 5.5, CC_ZB - 1.2, CC_ZB))                             # parts below
    return e, c


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, H in (("slim", 16.0), ("tall", 30.0)):
        body, lid = make_body(H), make_lid(H)
        # lid flipped onto its flat face, placed beside the body, both resting on z=0
        lid_print = lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, W + 2 * WALL + 8, H + LID_T))
        body_print = body.translate((0, 0, FLOOR))
        for part, shape in (("body", body_print), ("lid", lid_print)):
            exporters.export(shape, f"{out}/case-{name}-{part}.step")
            exporters.export(shape, f"{out}/case-{name}-{part}.stl", tolerance=0.02, angularTolerance=0.1)
        both = cq.Workplane("XY").add(body_print.vals()).add(lid_print.vals())
        exporters.export(both, f"{out}/case-{name}.3mf", tolerance=0.02, angularTolerance=0.1)
        exporters.export(both, f"{out}/case-{name}.step")
        print(name, "exported")
