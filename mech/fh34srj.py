"""3D models of the Hirose FH34SRJ 0.5 mm FPC connectors (24 and 6 contacts) for the board view.
Built from the datasheet: 1.0 mm high, contacts on both sides, back-flip actuator.
Origin and orientation match the KiCad footprint: x along the connector, contacts at y = -1.6, FPC enters from +y.
Run: QT_QPA_PLATFORM=offscreen freecad mech/fh34srj.py"""
import os, sys
import FreeCAD as App, Part, ImportGui

PITCH = 0.5
HEIGHT = 1.0           # above the board
BODY_DEPTH = 2.9       # y from -1.45 to +1.45
HOUSING_H = 0.75       # dark housing below the actuator
TAB_W, TAB_D, TAB_H = 0.4, 0.8, 0.5   # mounting tabs (metal)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(OUT, 'fh34srj.log')

def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, App.Vector(x0, y0, z0))

def build(contacts, name, dy):
    doc = App.newDocument(name)
    length = contacts * PITCH + 2.0                # datasheet dimension A (24 -> 14, 6 -> 5)
    half = length / 2
    parts = {}
    parts['Housing'] = (box(-half, -1.45 + dy, 0, half, 1.45 + dy, HOUSING_H), (0.12, 0.12, 0.12))
    parts['Actuator'] = (box(-half + 0.3, -1.35 + dy, HOUSING_H, half - 0.3, 0.9 + dy, HEIGHT), (0.85, 0.85, 0.80))
    tabs = box(half, 0.5 + dy, 0, half + TAB_W, 0.5 + dy + TAB_D, TAB_H).fuse(box(-half - TAB_W, 0.5 + dy, 0, -half, 0.5 + dy + TAB_D, TAB_H))
    parts['Tabs'] = (tabs, (0.75, 0.75, 0.78))
    contacts_shape = None
    for i in range(contacts):
        x = (i - (contacts - 1) / 2) * PITCH
        c = box(x - 0.15, -1.9 + dy, 0, x + 0.15, -1.3 + dy, 0.1)
        contacts_shape = c if contacts_shape is None else contacts_shape.fuse(c)
    parts['Contacts'] = (contacts_shape, (0.85, 0.65, 0.13))
    objs = []
    for label, (shape, color) in parts.items():
        o = doc.addObject('Part::Feature', label)
        o.Shape = shape
        objs.append((o, color))
        if not shape.isValid():
            raise RuntimeError(label + ' invalid')
    doc.recompute()
    return doc, objs

try:
    App.ParamGet("User parameter:BaseApp/Preferences/Mod/Import").SetInt("ImportMode", 0)
    import FreeCADGui as Gui
    with open(LOG, 'w') as log:
        for contacts, dy in ((24, 0.0), (6, 0.075)):   # the 6-pin footprint sits 0.075 mm further toward the FPC side
            name = 'FH34SRJ-%dS-0.5SH' % contacts
            doc, objs = build(contacts, name, dy)
            for o, color in objs:
                o.ViewObject.ShapeColor = color
            path = os.path.join(OUT, 'fh34srj_%d.step' % contacts)
            ImportGui.export([o for o, _ in objs], path)
            doc.saveAs(os.path.join(OUT, 'fh34srj_%d.FCStd' % contacts))
            bb = objs[0][0].Shape.BoundBox
            log.write('%s ok %s %.2f x %.2f\n' % (name, path, bb.XLength, bb.YLength))
except Exception as e:
    with open(LOG, 'a') as log:
        log.write('ERROR %r\n' % (e,))
os._exit(0)
