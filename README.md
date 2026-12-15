# AeroBox 200

An original automotive airbox assembly study. The goal was to design a serviceable enclosure, not to reverse-engineer or claim compatibility with a specific car.

![AeroBox exploded view](aerobox-exploded.jpg)

## Assembly

13 separate solids: an inlet housing with slotted mounting feet, an outlet cover with reinforcing ribs and cartridge retainers, a perimeter gasket, a rigid filter frame, a simplified 28-pleat media pack, four screw representations and four insert representations. The cartridge lifts out after the lid is removed. Screws and inserts use unthreaded geometry; media thickness and the gasket model do not describe filtration or compression behavior.

| Feature | Nominal design |
| --- | ---: |
| Overall envelope including ports and mounting feet | 286 × 182 × 120 mm |
| Flange plan | 220 × 160 mm |
| Fastener pattern | 202 × 142 mm |
| Inlet / outlet internal diameter | Ø41 / Ø53 mm |
| Replaceable cartridge | 192 × 132 × 22 mm |

Proposed housing material: 6061-T6 aluminum. Proposed gasket material: silicone. These are design choices, not a supplier specification. No vehicle fit, fastener preload, pressure drop, gasket compression, dynamic insertion path, vibration or temperature performance has been tested. The models are not validated for fabrication or road use.

## Open the project

- [FreeCAD assembly](AeroBox-200.FCStd): named solid components. To vary geometry, edit the dimensions in [make_airbox.py](make_airbox.py) and regenerate.
- [Blender project](AeroBox-200.blend): assembled and exploded scenes with individual components and studio lighting.
- [STEP assembly](AeroBox-200.step) and [component exports](models/): the assembly is in millimetres. Individual parts are provided as STLs, with separate STEP files for the five primary components.
- [Assembly sheet (Russian)](AeroBox-Assembly-Sheet.pdf) and [assembled render](aerobox-assembled.jpg).
- [Verification report](verification.json): 13 valid CAD solids, 78 paired interior-overlap checks in the assembled pose with no volumetric clash above 0.0001 mm³, and 13 solids on STEP re-import. Face contacts at mating surfaces are expected.
