# Parametric sign rail

This rail supports the bottom edge of a rigid sign panel. The two lips have a chamfered entry to guide the panel into a narrower, straight seating channel.

All dimensions are in millimetres. The seating channel is the panel thickness plus total clearance, which must be at least 0.20 mm. The chamfer widens the top opening and must leave material in both lips. The model does not account for print shrinkage, panel flex, fastening, or load capacity.

## Use

Use Python 3.10 or newer, OpenSCAD and Gmsh. On Ubuntu, OpenSCAD and Gmsh are available as the `openscad` and `gmsh` packages. Set `OPENSCAD` or `GMSH` to the corresponding executable path if it is outside your shell's search path.

```sh
python3 -m unittest discover -s tests -v
python3 rail.py configs/default.json
bash scripts/export-default.sh
```

The export writes `rail.stl`, `section.msh` and `report.json` to `build/default/`. The STL is the extruded rail. The mesh describes only its two-dimensional transverse section at z = 0. Use `python3 rail.py INPUT --output DIRECTORY` to generate CAD parameters, a Gmsh geometry file and a dimensional report for an individual input.

The **Default rail** workflow runs the geometry tests and uploads the default export as the `default-rail` artifact.
