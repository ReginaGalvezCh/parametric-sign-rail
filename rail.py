"""Prepare a sign rail cross-section for CAD and meshing."""

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


FIELDS = (
    "panel_mm", "clearance_mm", "wall_mm", "base_mm",
    "lip_mm", "lead_in_mm", "length_mm",
)
MIN_CLEARANCE = Decimal("0.20")


class GeometryError(ValueError):
    def __init__(self, rule, detail):
        super().__init__(f"{rule}: {detail}")
        self.rule = rule


def read_dimensions(path):
    data = json.loads(path.read_text(encoding="utf-8"),
                      parse_int=Decimal, parse_float=Decimal)
    if not isinstance(data, dict) or data.keys() != set(FIELDS):
        raise GeometryError("INVALID_FIELDS", f"expected these fields: {', '.join(FIELDS)}")
    for name in FIELDS:
        value = data[name]
        if not isinstance(value, Decimal) or not value.is_finite() or value <= 0:
            raise GeometryError("INVALID_DIMENSION", f"{name} must be a positive finite number")
    if data["clearance_mm"] < MIN_CLEARANCE:
        raise GeometryError(
            "SLOT_CLEARANCE_MIN",
            f"clearance_mm={data['clearance_mm']} mm; minimum is {MIN_CLEARANCE} mm",
        )
    if data["lead_in_mm"] >= min(data["wall_mm"], data["lip_mm"]):
        raise GeometryError(
            "LEAD_IN_LIMIT",
            "lead_in_mm must be smaller than both wall_mm and lip_mm",
        )
    return data


def cross_section(dimensions):
    wall = dimensions["wall_mm"]
    base = dimensions["base_mm"]
    opening = dimensions["panel_mm"] + dimensions["clearance_mm"]
    inner_edge = wall + opening
    width = inner_edge + wall
    top = base + dimensions["lip_mm"]
    lead_in = dimensions["lead_in_mm"]
    shoulder = top - lead_in
    return (
        (0, 0), (width, 0), (width, top), (inner_edge + lead_in, top),
        (inner_edge, shoulder), (inner_edge, base), (wall, base),
        (wall, shoulder), (wall - lead_in, top), (0, top),
    )


def write_parameters(dimensions, output):
    points = cross_section(dimensions)
    vertices = ", ".join(f"[{x:f}, {y:f}]" for x, y in points)
    (output / "parameters.scad").write_text(
        f"section = [{vertices}];\nlength = {dimensions['length_mm']:f};\n",
        encoding="utf-8",
    )

    geometry = ['Mesh.MshFileVersion = 2.2;']
    for index, (x, y) in enumerate(points, 1):
        geometry.append(f"Point({index}) = {{{x:f}, {y:f}, 0, 1.0}};")
    for index in range(1, len(points) + 1):
        next_point = index % len(points) + 1
        geometry.append(f"Line({index}) = {{{index}, {next_point}}};")
    edges = ", ".join(str(index) for index in range(1, len(points) + 1))
    geometry.extend((f"Curve Loop(1) = {{{edges}}};", "Plane Surface(1) = {1};"))
    (output / "section.geo").write_text("\n".join(geometry) + "\n", encoding="utf-8")

    report = {
        "units": "mm",
        "dimensions": {name: format(dimensions[name], "f") for name in FIELDS},
        "slot_mm": format(dimensions["panel_mm"] + dimensions["clearance_mm"], "f"),
        "mesh_scope": "2D cross-section at z = 0",
    }
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, help="write CAD parameters, mesh geometry and report")
    args = parser.parse_args()
    try:
        dimensions = read_dimensions(args.input)
        if args.output is not None:
            args.output.mkdir(parents=True, exist_ok=True)
            write_parameters(dimensions, args.output)
    except GeometryError as error:
        parser.exit(2, f"{error}\n")
    except (ValueError, InvalidOperation, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Validated {args.input}")


if __name__ == "__main__":
    main()
