#!/usr/bin/env python3
"""Check KiCad layout rules that DRC does not cover.

Reads a ``.kicad_pcb`` s-expression and a project rules file. Does not import
``pcbnew`` and does not modify the board. ``kicad-cli`` has no command for
decoupling order, a ground via beside a signal via, or IPC-2221 width, so
those checks are done from the board file. Run DRC separately.

Pad positions use KiCad's ``RotatePoint`` (Y-down board coordinates, positive
angle counterclockwise). A back-side footprint is not mirrored again: the
board file already stores that footprint's local pad coordinates.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

K_EXTERNAL = 0.048
K_INTERNAL = 0.024
B_EXP = 0.44
C_EXP = 0.725
UM_PER_MIL = 25.4
CHART_CURRENT_MAX_A = 35.0
CHART_RISE_MIN_C = 10.0
CHART_RISE_MAX_C = 100.0
CHART_COPPER_MIN_UM = 17.5  # 0.5 oz at the 35 µm/oz nominal used by this fit
CHART_COPPER_MAX_UM = 105.0  # 3 oz at that same nominal
CHART_WIDTH_MAX_MM = 10.16
OUTER_LAYERS = {"F.Cu", "B.Cu"}
DISTANCE_TOLERANCE_MM = 1e-4
ORDER_TOLERANCE_MM = 0.01
WIDTH_TOLERANCE_MM = 1e-4

LIMITATIONS = [
    "Distances are center-to-center millimetres taken from the board file.",
    "Back-side footprints are not mirrored a second time.",
    "Track and arc widths come from the file. Zone necks are not measured.",
    "A pad center inside a ground fill polygon does not prove the plane is solid.",
    "Signal vias are vias whose net is neither a ground net nor a declared current net.",
    "This is not DRC and not an electrical, thermal, or manufacturing release.",
]

_NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z")
_INT = re.compile(r"[0-9]+\Z")


def ipc2221_width(current_a, temp_rise_c, copper_um, external):
    """Return the IPC-2221 chart-fit width for one uniform trace.

    ``I = k * ΔT^0.44 * A^0.725`` with ``A`` in mil² and ``I`` in amperes.
    ``k`` is 0.048 on an external layer and 0.024 on an internal layer.
    Thickness is the caller's finished copper in micrometres; 35 µm is the
    nominal ounce used with the 1.378 mil/oz conversion, not a default.
    """
    k = K_EXTERNAL if external else K_INTERNAL
    area_mil2 = (current_a / (k * temp_rise_c**B_EXP)) ** (1.0 / C_EXP)
    thickness_mil = copper_um / UM_PER_MIL
    width_mil = area_mil2 / thickness_mil
    width_mm = width_mil * 0.0254
    notes = []
    if current_a > CHART_CURRENT_MAX_A:
        notes.append("current above 35 A")
    if not (CHART_RISE_MIN_C <= temp_rise_c <= CHART_RISE_MAX_C):
        notes.append("temperature rise outside 10–100 °C")
    if not (CHART_COPPER_MIN_UM <= copper_um <= CHART_COPPER_MAX_UM):
        notes.append("copper thickness outside 17.5–105 µm (0.5–3 oz at 35 µm/oz)")
    if width_mm > CHART_WIDTH_MAX_MM:
        notes.append("calculated width above 10.16 mm")
    return {
        "k": k,
        "b": B_EXP,
        "c": C_EXP,
        "area_mil2": area_mil2,
        "thickness_mil": thickness_mil,
        "width_mil": width_mil,
        "width_mm": width_mm,
        "outside_chart_range": bool(notes),
        "chart_range_notes": notes,
    }


def current_from_area_mil2(area_mil2, temp_rise_c, external):
    """Return current in amperes for a cross-section already in mil²."""
    k = K_EXTERNAL if external else K_INTERNAL
    return k * (temp_rise_c**B_EXP) * (area_mil2**C_EXP)


def rotate_xy(x, y, degrees):
    """Rotate a footprint-local offset with KiCad's Y-down ``RotatePoint``."""
    radians = math.radians(degrees)
    cosine = math.cos(radians)
    sine = math.sin(radians)
    return (x * cosine + y * sine, -x * sine + y * cosine)


def point_in_polygon(x, y, polygon):
    """Return whether ``(x, y)`` is inside or on the boundary of ``polygon``."""
    inside = False
    count = len(polygon)
    for index in range(count):
        x1, y1 = polygon[index]
        x2, y2 = polygon[(index + 1) % count]
        if _on_segment(x, y, x1, y1, x2, y2):
            return True
        crosses = (y1 > y) != (y2 > y)
        if crosses and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def _on_segment(x, y, x1, y1, x2, y2, tolerance=1e-9):
    cross = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)
    if abs(cross) > tolerance:
        return False
    dot = (x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)
    if dot < -tolerance:
        return False
    length2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
    return dot <= length2 + tolerance


def tokenize(text):
    """Tokenize a KiCad s-expression into parens and ``(kind, text)`` atoms."""
    tokens = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if char.isspace():
            index += 1
            continue
        if char in "()":
            tokens.append(char)
            index += 1
            continue
        if char == '"':
            index += 1
            chars = []
            while index < length:
                if text[index] == "\\":
                    if index + 1 >= length:
                        raise ValueError("unterminated string escape")
                    chars.append(text[index + 1])
                    index += 2
                    continue
                if text[index] == '"':
                    index += 1
                    break
                chars.append(text[index])
                index += 1
            else:
                raise ValueError("unterminated string")
            tokens.append(("str", "".join(chars)))
            continue
        start = index
        while index < length and not text[index].isspace() and text[index] not in "()\"":
            index += 1
        tokens.append(("atom", text[start:index]))
    return tokens


def parse_sexpr(text):
    """Parse one top-level KiCad s-expression."""
    tokens = tokenize(text)

    def read(position):
        if position >= len(tokens):
            raise ValueError("unexpected end of board file")
        token = tokens[position]
        if token == "(":
            items = []
            position += 1
            while position < len(tokens) and tokens[position] != ")":
                node, position = read(position)
                items.append(node)
            if position >= len(tokens) or tokens[position] != ")":
                raise ValueError("unclosed list in board file")
            return items, position + 1
        if token == ")":
            raise ValueError("unexpected ')' in board file")
        return token, position + 1

    if not tokens:
        raise ValueError("board file is empty")
    node, position = read(0)
    if position != len(tokens):
        raise ValueError("board file has trailing data after the root list")
    if head(node) != "kicad_pcb":
        raise ValueError("root form is not kicad_pcb")
    return node


def head(node):
    if isinstance(node, list) and node and isinstance(node[0], tuple) and node[0][0] == "atom":
        return node[0][1]
    return None


def scalars(node):
    return [child[1] for child in node[1:] if isinstance(child, tuple)]


def numbers(node):
    values = []
    for child in node[1:]:
        if isinstance(child, tuple) and _NUMBER.fullmatch(child[1]):
            values.append(float(child[1]))
    return values


def direct_children(node, name):
    return [child for child in node[1:] if isinstance(child, list) and head(child) == name]


def is_locked(node):
    """Return whether a footprint, track, arc, or via carries KiCad's locked flag."""
    for child in node[1:]:
        if child == ("atom", "locked"):
            return True
        if isinstance(child, list) and head(child) == "locked":
            values = scalars(child)
            if not values:
                return True
            return values[0] in {"yes", "true"}
    return False


def net_spec(node):
    """Return ``(code, name)`` from ``(net N)``, ``(net N "NAME")``, or ``(net "NAME")``."""
    code = None
    name = None
    for child in node[1:]:
        if not isinstance(child, tuple):
            continue
        text = child[1]
        if code is None and name is None and _INT.fullmatch(text):
            code = int(text)
            continue
        if name is None:
            name = text
    return code, name


def first_named_text(node, name):
    for child in direct_children(node, name):
        values = scalars(child)
        if values:
            return values[0]
    return None


def placement(node):
    placements = direct_children(node, "at")
    if not placements:
        return None
    values = numbers(placements[0])
    if len(values) < 2:
        return None
    rotation = values[2] if len(values) >= 3 else 0.0
    return values[0], values[1], rotation


def layer_names(node):
    names = []
    for child in node[1:]:
        if isinstance(child, list) and head(child) in {"layer", "layers"}:
            names.extend(scalars(child))
    return names


def find_named(node, name):
    found = []

    def walk(current):
        if not isinstance(current, list):
            return
        if head(current) == name:
            found.append(current)
            return
        for child in current[1:]:
            if isinstance(child, list):
                walk(child)

    walk(node)
    return found


def polygon_points(node):
    points = []
    for pts in find_named(node, "pts"):
        for child in pts[1:]:
            if head(child) != "xy":
                continue
            values = numbers(child)
            if len(values) >= 2:
                points.append((values[0], values[1]))
    return points


class Pad:
    def __init__(self, number, net, x, y):
        self.number = number
        self.net = net
        self.x = x
        self.y = y


class Footprint:
    def __init__(self, reference, layer, x, y, rotation, locked, pads):
        self.reference = reference
        self.layer = layer
        self.x = x
        self.y = y
        self.rotation = rotation
        self.locked = locked
        self.pads = pads


class Copper:
    def __init__(self, kind, net, width, layer, locked, x, y):
        self.kind = kind
        self.net = net
        self.width = width
        self.layer = layer
        self.locked = locked
        self.x = x
        self.y = y


class Zone:
    def __init__(self, net, layers, polygons):
        self.net = net
        self.layers = layers
        self.polygons = polygons


class Board:
    def __init__(self, footprints, tracks, vias, zones):
        self.footprints = footprints
        self.tracks = tracks
        self.vias = vias
        self.zones = zones
        self.by_ref = {}
        self.duplicate_refs = []
        for footprint in footprints:
            if footprint.reference in self.by_ref:
                self.duplicate_refs.append(footprint.reference)
            self.by_ref[footprint.reference] = footprint


def _resolve(code, name, table):
    if name:
        return name
    if code is not None:
        return table.get(code)
    return None


def _reference(node):
    for child in direct_children(node, "property"):
        values = scalars(child)
        if len(values) >= 2 and values[0] == "Reference":
            return values[1]
    for child in direct_children(node, "fp_text"):
        values = scalars(child)
        if len(values) >= 2 and values[0] == "reference":
            return values[1]
    return None


def _load_pad(node, footprint_xy, rotation, table):
    values = scalars(node)
    if not values:
        raise ValueError("pad has no pad number")
    at = placement(node)
    if at is None:
        raise ValueError(f"pad {values[0]} has no placement")
    local_x, local_y = rotate_xy(at[0], at[1], rotation)
    net_nodes = direct_children(node, "net")
    code, name = net_spec(net_nodes[0]) if net_nodes else (None, None)
    return Pad(values[0], _resolve(code, name, table), footprint_xy[0] + local_x, footprint_xy[1] + local_y)


def _load_footprint(node, table):
    at = placement(node)
    reference = _reference(node) or "<no-reference>"
    if at is None:
        raise ValueError(f"footprint {reference} has no placement")
    layers = layer_names(node)
    layer = layers[0] if layers else None
    pads = [
        _load_pad(pad, (at[0], at[1]), at[2], table) for pad in direct_children(node, "pad")
    ]
    return Footprint(reference, layer, at[0], at[1], at[2], is_locked(node), pads)


def _load_track(node, kind, table):
    at_start = direct_children(node, "start")
    if not at_start or len(numbers(at_start[0])) < 2:
        raise ValueError(f"{kind} is missing start coordinates")
    start = numbers(at_start[0])
    width_nodes = direct_children(node, "width")
    if not width_nodes or not numbers(width_nodes[0]):
        raise ValueError(f"{kind} is missing width")
    layers = layer_names(node)
    net_nodes = direct_children(node, "net")
    code, name = net_spec(net_nodes[0]) if net_nodes else (None, None)
    return Copper(
        kind,
        _resolve(code, name, table),
        numbers(width_nodes[0])[0],
        layers[0] if layers else None,
        is_locked(node),
        start[0],
        start[1],
    )


def _load_via(node, table):
    at = placement(node)
    if at is None:
        raise ValueError("via has no placement")
    net_nodes = direct_children(node, "net")
    code, name = net_spec(net_nodes[0]) if net_nodes else (None, None)
    return Copper("via", _resolve(code, name, table), None, None, is_locked(node), at[0], at[1])


def _load_zone(node, table):
    net_nodes = direct_children(node, "net")
    code, name = net_spec(net_nodes[0]) if net_nodes else (None, None)
    named = first_named_text(node, "net_name")
    polygons = []
    for filled in find_named(node, "filled_polygon"):
        points = polygon_points(filled)
        if len(points) < 3:
            continue
        layers = layer_names(filled)
        polygons.append((layers[0] if layers else None, points))
    return Zone(named or _resolve(code, name, table), layer_names(node), polygons)


def load_board(path):
    """Load footprints, tracks, vias, and zones from a ``.kicad_pcb`` file."""
    text = Path(path).read_text(encoding="utf-8")
    root = parse_sexpr(text)
    table = {}
    for node in direct_children(root, "net"):
        code, name = net_spec(node)
        if code is not None and name:
            table[code] = name
    footprints = []
    tracks = []
    vias = []
    zones = []

    def walk(node):
        if not isinstance(node, list):
            return
        kind = head(node)
        if kind in {"footprint", "module"}:
            footprints.append(_load_footprint(node, table))
            return
        if kind == "segment":
            tracks.append(_load_track(node, "segment", table))
            return
        if kind == "arc":
            tracks.append(_load_track(node, "arc", table))
            return
        if kind == "via":
            vias.append(_load_via(node, table))
            return
        if kind == "zone":
            zones.append(_load_zone(node, table))
            return
        for child in node[1:]:
            if isinstance(child, list):
                walk(child)

    walk(root)
    return Board(footprints, tracks, vias, zones)


def _positive(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a number")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{label} must be greater than zero")
    return float(value)


def _string_list(value, label, allow_empty):
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{label} must be a list of non-empty strings")
    if not allow_empty and not value:
        raise ValueError(f"{label} must not be empty")
    return value


def load_rules(path):
    """Load and structurally validate a layout-rules JSON file."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("rules file must be a JSON object")
    required = (
        "ground_nets",
        "ground_layer",
        "dense_side",
        "decoupling_max_mm",
        "via_after_cap_max_mm",
        "ground_via_max_mm",
        "decoupling",
        "currents",
    )
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError(f"rules file is missing {', '.join(missing)}")
    rules = {
        "ground_nets": _string_list(data["ground_nets"], "ground_nets", allow_empty=False),
        "ground_layer": _required_text(data["ground_layer"], "ground_layer"),
        "dense_side": _required_text(data["dense_side"], "dense_side"),
        "decoupling_max_mm": _positive(data["decoupling_max_mm"], "decoupling_max_mm"),
        "via_after_cap_max_mm": _positive(data["via_after_cap_max_mm"], "via_after_cap_max_mm"),
        "ground_via_max_mm": _positive(data["ground_via_max_mm"], "ground_via_max_mm"),
        "decoupling": _assignments(data["decoupling"]),
        "currents": _currents(data["currents"]),
        "blocks": _string_list(data.get("blocks", []), "blocks", allow_empty=True),
        "decoupling_exception": _optional_text(data.get("decoupling_exception"), "decoupling_exception"),
        "currents_exception": _optional_text(data.get("currents_exception"), "currents_exception"),
        "ground_cover_exclude_refs": _string_list(
            data.get("ground_cover_exclude_refs", []),
            "ground_cover_exclude_refs",
            allow_empty=True,
        ),
    }
    return rules


def _required_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value


def _optional_text(value, label):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string")
    return value


def _assignments(value):
    if not isinstance(value, list):
        raise ValueError("decoupling must be a list")
    assignments = []
    for index, entry in enumerate(value, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"decoupling entry {index} must be an object")
        for key in ("ic", "pin", "capacitor"):
            if key not in entry:
                raise ValueError(f"decoupling entry {index} is missing {key}")
        pin = entry["pin"]
        if isinstance(pin, bool) or not isinstance(pin, (str, int)):
            raise ValueError(f"decoupling entry {index} pin must be a string or integer")
        assignments.append(
            {
                "ic": _required_text(entry["ic"], f"decoupling entry {index} ic"),
                "pin": str(pin),
                "capacitor": _required_text(entry["capacitor"], f"decoupling entry {index} capacitor"),
            }
        )
    return assignments


def _currents(value):
    if not isinstance(value, list):
        raise ValueError("currents must be a list")
    currents = []
    for index, entry in enumerate(value, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"currents entry {index} must be an object")
        for key in ("net", "current_a", "temp_rise_c", "copper_um", "external"):
            if key not in entry:
                raise ValueError(f"currents entry {index} is missing {key}")
        if not isinstance(entry["external"], bool):
            raise ValueError(f"currents entry {index} external must be a boolean")
        item = {
            "net": _required_text(entry["net"], f"currents entry {index} net"),
            "current_a": _positive(entry["current_a"], f"currents entry {index} current_a"),
            "temp_rise_c": _positive(entry["temp_rise_c"], f"currents entry {index} temp_rise_c"),
            "copper_um": _positive(entry["copper_um"], f"currents entry {index} copper_um"),
            "external": entry["external"],
        }
        if "narrowest_copper_mm" in entry and entry["narrowest_copper_mm"] is not None:
            item["narrowest_copper_mm"] = _positive(
                entry["narrowest_copper_mm"], f"currents entry {index} narrowest_copper_mm"
            )
        currents.append(item)
    return currents


def valid_exception(text):
    """Return whether an empty-section exception cites a ``D-`` decision."""
    return isinstance(text, str) and "D-" in text and len(text.strip()) >= 8


def _record(status, rule, item, detail, **numbers):
    row = {"status": status, "rule": rule, "item": item, "detail": detail}
    for key, value in numbers.items():
        if isinstance(value, float):
            row[key] = round(value, 6)
        elif value is not None:
            row[key] = value
    return row


def _fail(rule, item, detail, **numbers):
    return _record("fail", rule, item, detail, **numbers)


def _ok(rule, item, detail, **numbers):
    return _record("pass", rule, item, detail, **numbers)


def _distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def _nearest(origin, candidates):
    if not candidates:
        return None, None
    best = min(candidates, key=lambda item: _distance(origin, item))
    return best, _distance(origin, best)


def check_board(board, rules):
    """Return the layout-check report for a loaded board and rules object."""
    results = []
    exceptions = []
    if board.duplicate_refs:
        for reference in sorted(set(board.duplicate_refs)):
            results.append(_fail("identity", reference, "duplicate reference designator"))
    _section(
        results,
        exceptions,
        rules["decoupling"],
        rules["decoupling_exception"],
        "section_decoupling",
        "decoupling",
        _ic_like_refs(board),
    )
    _section(results, exceptions, rules["currents"], rules["currents_exception"], "section_currents", "currents", [])
    for reference in sorted(_block_refs(rules)):
        footprint = board.by_ref.get(reference)
        if footprint is None or reference in board.duplicate_refs:
            results.append(_fail("block_locked", reference, "footprint is missing"))
        elif not footprint.locked:
            results.append(_fail("block_locked", reference, "footprint is not locked"))
        else:
            results.append(_ok("block_locked", reference, "footprint is locked"))
    for entry in rules["decoupling"]:
        _check_decoupling(board, rules, entry, results)
    for entry in rules["currents"]:
        _check_current(board, entry, results)
    _check_signal_vias(board, rules, results)
    _check_ground_plane(board, rules, results)
    results.sort(key=lambda row: (row["rule"], row["item"], row["detail"]))
    violations = [row for row in results if row["status"] == "fail"]
    return {
        "ok": not violations,
        "violation_count": len(violations),
        "exceptions": exceptions,
        "results": results,
        "board": {
            "footprints": len(board.footprints),
            "tracks": len(board.tracks),
            "vias": len(board.vias),
            "zones": len(board.zones),
        },
        "limitations": LIMITATIONS,
    }


def _ic_like_refs(board):
    """Return U/IC/C designators. A prefix heuristic, not a part classification."""
    pattern = re.compile(r"(?:IC|U|C)\d+\Z")
    return sorted(fp.reference for fp in board.footprints if pattern.fullmatch(fp.reference))


def _section(results, exceptions, entries, excuse, rule, label, blockers):
    if entries:
        return
    if blockers:
        results.append(
            _fail(
                rule,
                label,
                "list is empty while these footprints are on the board: " + ", ".join(blockers),
            )
        )
        return
    if valid_exception(excuse):
        exceptions.append({"rule": rule, "detail": excuse})
        results.append(_ok(rule, label, "empty list is recorded as an exception"))
        return
    results.append(
        _fail(
            rule,
            label,
            "list is empty; add entries or an exception string that cites a D- decision",
        )
    )


def _block_refs(rules):
    refs = set(rules["blocks"])
    for entry in rules["decoupling"]:
        refs.add(entry["ic"])
        refs.add(entry["capacitor"])
    return refs


def _check_decoupling(board, rules, entry, results):
    item = f"{entry['ic']}:{entry['pin']} {entry['capacitor']}"
    ic = board.by_ref.get(entry["ic"])
    cap = board.by_ref.get(entry["capacitor"])
    if ic is None or cap is None or entry["ic"] in board.duplicate_refs or entry["capacitor"] in board.duplicate_refs:
        results.append(_fail("decoupling_nets", item, "IC or capacitor footprint is missing"))
        return
    pins = [pad for pad in ic.pads if pad.number == entry["pin"]]
    if len(pins) != 1:
        detail = "pin not found" if not pins else "pin number matches more than one pad"
        results.append(_fail("decoupling_nets", item, detail))
        return
    pin = pins[0]
    if not pin.net:
        results.append(_fail("decoupling_nets", item, "IC pin net is missing or unresolved"))
        return
    power_pads = [pad for pad in cap.pads if pad.net == pin.net]
    other_pads = [pad for pad in cap.pads if pad.net and pad.net != pin.net]
    if not power_pads:
        results.append(_fail("decoupling_nets", item, f"capacitor has no pad on {pin.net}"))
        return
    cap_pad = min(power_pads, key=lambda pad: _distance(pin, pad))
    distance = _distance(pin, cap_pad)
    limit = rules["decoupling_max_mm"]
    if distance <= limit + DISTANCE_TOLERANCE_MM:
        results.append(
            _ok(
                "decoupling_distance",
                item,
                f"capacitor pad is {distance:.3f} mm from the IC pin",
                distance_mm=distance,
                limit_mm=limit,
            )
        )
    else:
        results.append(
            _fail(
                "decoupling_distance",
                item,
                f"capacitor pad is {distance:.3f} mm from the IC pin; limit is {limit:.3f} mm",
                distance_mm=distance,
                limit_mm=limit,
            )
        )
    ground_pads = [pad for pad in other_pads if pad.net in rules["ground_nets"]]
    if not ground_pads:
        if not other_pads:
            detail = "capacitor does not span a second net"
        else:
            detail = f"capacitor second net {other_pads[0].net} is not a declared ground net"
        results.append(_fail("decoupling_nets", item, detail))
    else:
        ground_pad = min(ground_pads, key=lambda pad: _distance(cap_pad, pad))
        via, via_distance = _nearest(
            ground_pad, [candidate for candidate in board.vias if candidate.net in rules["ground_nets"]]
        )
        via_limit = rules["via_after_cap_max_mm"]
        if via is not None and via_distance <= via_limit + DISTANCE_TOLERANCE_MM:
            results.append(
                _ok(
                    "decoupling_ground_via",
                    item,
                    f"ground via is {via_distance:.3f} mm from the capacitor ground pad",
                    distance_mm=via_distance,
                    limit_mm=via_limit,
                )
            )
        else:
            shown = "none" if via_distance is None else f"{via_distance:.3f} mm"
            results.append(
                _fail(
                    "decoupling_ground_via",
                    item,
                    f"ground via distance is {shown}; limit is {via_limit:.3f} mm",
                    distance_mm=via_distance,
                    limit_mm=via_limit,
                )
            )
    via, cap_via_distance = _nearest(cap_pad, [candidate for candidate in board.vias if candidate.net == pin.net])
    if via is None:
        results.append(_fail("decoupling_order", item, f"no via on {pin.net}"))
        return
    pin_via_distance = _distance(pin, via)
    close = cap_via_distance <= rules["via_after_cap_max_mm"] + DISTANCE_TOLERANCE_MM
    beyond = pin_via_distance + ORDER_TOLERANCE_MM >= distance
    if close and beyond:
        results.append(
            _ok(
                "decoupling_order",
                item,
                "via is at or beyond the capacitor and within the via limit",
                distance_mm=cap_via_distance,
                pin_distance_mm=pin_via_distance,
                limit_mm=rules["via_after_cap_max_mm"],
            )
        )
        return
    reasons = []
    if not close:
        reasons.append(
            f"via is {cap_via_distance:.3f} mm from the capacitor; limit is {rules['via_after_cap_max_mm']:.3f} mm"
        )
    if not beyond:
        reasons.append(
            f"via is {pin_via_distance:.3f} mm from the IC pin, closer than the capacitor at {distance:.3f} mm"
        )
    results.append(
        _fail(
            "decoupling_order",
            item,
            "; ".join(reasons),
            distance_mm=cap_via_distance,
            pin_distance_mm=pin_via_distance,
            limit_mm=rules["via_after_cap_max_mm"],
        )
    )


def _check_current(board, entry, results):
    net = entry["net"]
    calc = ipc2221_width(entry["current_a"], entry["temp_rise_c"], entry["copper_um"], entry["external"])
    required = calc["width_mm"]
    if calc["outside_chart_range"]:
        results.append(
            _fail(
                "current_chart_range",
                net,
                "; ".join(calc["chart_range_notes"]),
                required_width_mm=required,
            )
        )
    else:
        results.append(
            _ok(
                "current_chart_range",
                net,
                "inputs are inside the stated IPC-2221 chart bounds",
                required_width_mm=required,
            )
        )
    tracks = [track for track in board.tracks if track.net == net]
    vias = [via for via in board.vias if via.net == net]
    zones = [zone for zone in board.zones if zone.net == net]
    inner_tracks = [track for track in tracks if track.layer not in OUTER_LAYERS]
    inner_zones = [zone for zone in zones if any(layer not in OUTER_LAYERS for layer in zone.layers)]
    if entry["external"] and (inner_tracks or inner_zones):
        results.append(
            _fail(
                "current_layer",
                net,
                "external chart constant was used on copper that is not on F.Cu or B.Cu",
                required_width_mm=required,
            )
        )
    elif tracks or zones:
        results.append(
            _ok(
                "current_layer",
                net,
                "declared external/internal constant is not less conservative than the copper layers",
                required_width_mm=required,
            )
        )
    narrow = [track for track in tracks if track.width + WIDTH_TOLERANCE_MM < required]
    if not tracks and not zones:
        results.append(_fail("current_width", net, "no track, arc, or zone on this net", required_width_mm=required))
    elif narrow:
        smallest = min(track.width for track in narrow)
        results.append(
            _fail(
                "current_width",
                net,
                f"narrowest track is {smallest:.3f} mm; IPC-2221 width is {required:.3f} mm",
                measured_width_mm=smallest,
                required_width_mm=required,
            )
        )
    elif tracks:
        smallest = min(track.width for track in tracks)
        results.append(
            _ok(
                "current_width",
                net,
                f"narrowest track is {smallest:.3f} mm; IPC-2221 width is {required:.3f} mm",
                measured_width_mm=smallest,
                required_width_mm=required,
            )
        )
    if zones:
        measured = entry.get("narrowest_copper_mm")
        if measured is None:
            results.append(
                _fail(
                    "current_unmeasured",
                    net,
                    "a zone carries this net and narrowest_copper_mm is not set",
                    required_width_mm=required,
                )
            )
        elif measured + WIDTH_TOLERANCE_MM < required:
            results.append(
                _fail(
                    "current_width",
                    net,
                    f"recorded narrowest copper is {measured:.3f} mm; IPC-2221 width is {required:.3f} mm",
                    measured_width_mm=measured,
                    required_width_mm=required,
                )
            )
        else:
            results.append(
                _ok(
                    "current_unmeasured",
                    net,
                    f"recorded narrowest copper is {measured:.3f} mm",
                    measured_width_mm=measured,
                    required_width_mm=required,
                )
            )
    unlocked = [item for item in tracks + vias if not item.locked]
    if unlocked:
        results.append(
            _fail("power_locked", net, f"{len(unlocked)} track, arc, or via is unlocked")
        )
    elif tracks or vias:
        results.append(_ok("power_locked", net, "tracks and vias on this current net are locked"))
    elif zones:
        results.append(
            _ok("power_locked", net, "zone only; this checker does not read a lock flag from zones")
        )
    else:
        results.append(_fail("power_locked", net, "no power copper on this net"))


def _check_signal_vias(board, rules, results):
    power = {entry["net"] for entry in rules["currents"]}
    ground = set(rules["ground_nets"])
    unresolved = [via for via in board.vias if not via.net]
    for via in unresolved:
        results.append(
            _fail("ground_via", f"via @{via.x:.3f},{via.y:.3f}", "via net is missing or unresolved")
        )
    signal = [via for via in board.vias if via.net and via.net not in ground and via.net not in power]
    if not signal and not unresolved:
        results.append(_ok("ground_via", "board", "no signal vias"))
        return
    ground_vias = [via for via in board.vias if via.net in ground]
    limit = rules["ground_via_max_mm"]
    for via in signal:
        item = f"{via.net} @{via.x:.3f},{via.y:.3f}"
        neighbour, distance = _nearest(via, ground_vias)
        if neighbour is not None and distance <= limit + DISTANCE_TOLERANCE_MM:
            results.append(
                _ok(
                    "ground_via",
                    item,
                    f"nearest ground via is {distance:.3f} mm away",
                    distance_mm=distance,
                    limit_mm=limit,
                )
            )
        else:
            shown = "none" if distance is None else f"{distance:.3f} mm"
            results.append(
                _fail(
                    "ground_via",
                    item,
                    f"nearest ground via is {shown}; limit is {limit:.3f} mm",
                    distance_mm=distance,
                    limit_mm=limit,
                )
            )


def _ground_polygons(board, rules):
    layer = rules["ground_layer"]
    polygons = []
    for zone in board.zones:
        if zone.net not in rules["ground_nets"]:
            continue
        for poly_layer, points in zone.polygons:
            if poly_layer and poly_layer != layer:
                continue
            if not poly_layer and layer not in zone.layers:
                continue
            polygons.append(points)
    return polygons


def _check_ground_plane(board, rules, results):
    excluded = set(rules["ground_cover_exclude_refs"])
    pads = []
    for footprint in board.footprints:
        if footprint.layer != rules["dense_side"] or footprint.reference in excluded:
            continue
        if footprint.reference in board.duplicate_refs:
            continue
        for pad in footprint.pads:
            if pad.net:
                pads.append((footprint, pad))
    if not pads:
        results.append(
            _fail("ground_plane", rules["ground_layer"], "no netted pads on the dense side to test")
        )
        return
    polygons = _ground_polygons(board, rules)
    if not polygons:
        results.append(
            _fail(
                "ground_plane",
                rules["ground_layer"],
                "no filled ground polygon on the declared layer; refill zones before treating this as covered",
            )
        )
        return
    misses = []
    for footprint, pad in pads:
        if not any(point_in_polygon(pad.x, pad.y, polygon) for polygon in polygons):
            misses.append(f"{footprint.reference}:{pad.number}")
    if misses:
        shown = ", ".join(misses[:8])
        extra = "" if len(misses) <= 8 else f" (+{len(misses) - 8} more)"
        results.append(
            _fail(
                "ground_plane",
                rules["ground_layer"],
                f"pad centers outside the ground fill: {shown}{extra}",
            )
        )
        return
    results.append(
        _ok(
            "ground_plane",
            rules["ground_layer"],
            f"{len(pads)} netted pad centers on {rules['dense_side']} fall inside a ground fill polygon",
        )
    )


def power_status(board, rules):
    """Return power-copper readiness and the nets still lacking a track or zone."""
    issues = []
    zone_only = []
    if not rules["currents"] and not valid_exception(rules["currents_exception"]):
        issues.append("no current nets declared")
    for entry in rules["currents"]:
        net = entry["net"]
        tracks = [track for track in board.tracks if track.net == net]
        vias = [via for via in board.vias if via.net == net]
        zones = [zone for zone in board.zones if zone.net == net]
        if not tracks and not vias and not zones:
            issues.append(f"{net}: no power copper")
            continue
        unlocked = [item for item in tracks + vias if not item.locked]
        if unlocked:
            issues.append(f"{net}: {len(unlocked)} unlocked track, arc, or via")
        if not tracks and not vias and zones:
            zone_only.append(net)
    ground = set(rules["ground_nets"])
    power = {entry["net"] for entry in rules["currents"]}
    routed = {track.net for track in board.tracks if track.net}
    routed.update(zone.net for zone in board.zones if zone.net)
    pad_nets = {pad.net for footprint in board.footprints for pad in footprint.pads if pad.net}
    pending = sorted(net for net in pad_nets if net not in ground and net not in power and net not in routed)
    return {
        "power_ready": not issues,
        "power_issues": issues,
        "zone_only_power_nets": zone_only,
        "autorouter_nets": pending,
        "limitations": [
            "This command does not route.",
            "A net with any track, arc, or zone is omitted from autorouter_nets. That is not a ratsnest.",
            "Connectivity still comes from kicad-cli pcb drc.",
        ],
    }


def tile_board(board, rows, cols):
    """Split footprint origins into a row/column grid."""
    if rows < 1 or cols < 1:
        raise ValueError("rows and cols must be at least 1")
    if not board.footprints:
        return {"rows": rows, "cols": cols, "bbox_mm": None, "tiles": [], "footprints": []}
    min_x = min(item.x for item in board.footprints)
    max_x = max(item.x for item in board.footprints)
    min_y = min(item.y for item in board.footprints)
    max_y = max(item.y for item in board.footprints)
    width = max(max_x - min_x, 1e-9)
    height = max(max_y - min_y, 1e-9)
    assigned = []
    for footprint in board.footprints:
        col = min(cols - 1, int((footprint.x - min_x) / width * cols))
        row = min(rows - 1, int((footprint.y - min_y) / height * rows))
        assigned.append(
            {
                "ref": footprint.reference,
                "x": round(footprint.x, 6),
                "y": round(footprint.y, 6),
                "row": row,
                "col": col,
            }
        )
    tiles = []
    for row in range(rows):
        for col in range(cols):
            refs = [item["ref"] for item in assigned if item["row"] == row and item["col"] == col]
            tiles.append({"row": row, "col": col, "refs": refs})
    return {
        "rows": rows,
        "cols": cols,
        "bbox_mm": {"min_x": min_x, "min_y": min_y, "max_x": max_x, "max_y": max_y},
        "tiles": tiles,
        "footprints": assigned,
    }


def _emit(payload, code):
    print(json.dumps(payload, indent=2))
    return code


def _fail_input(message):
    return _emit({"ok": False, "error": message}, 2)


def _rounded_calc(current_a, temp_rise_c, copper_um, external):
    calc = ipc2221_width(current_a, temp_rise_c, copper_um, external)
    for key in ("area_mil2", "thickness_mil", "width_mil", "width_mm"):
        calc[key] = round(calc[key], 6)
    calc.update(
        {
            "formula": "IPC-2221 chart fit I = k * dT^0.44 * A^0.725",
            "current_a": current_a,
            "temp_rise_c": temp_rise_c,
            "copper_um": copper_um,
            "external": external,
            "units": {
                "width_mm": "millimetres",
                "area_mil2": "square mils",
                "copper_um": "micrometres of finished copper",
            },
        }
    )
    return calc


def main(argv=None):
    """Parse arguments and run one subcommand. Return a process exit code."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    width = sub.add_parser("ipc2221", help="calculate an IPC-2221 chart-fit trace width")
    width.add_argument("--current-a", type=float, required=True)
    width.add_argument("--temp-rise-c", type=float, required=True)
    width.add_argument("--copper-um", type=float, required=True)
    layer = width.add_mutually_exclusive_group(required=True)
    layer.add_argument("--external", action="store_true")
    layer.add_argument("--internal", action="store_true")

    check = sub.add_parser("check", help="check a board against a rules file; exit 1 on any violation")
    check.add_argument("--board", type=Path, required=True)
    check.add_argument("--rules", type=Path, required=True)

    pending = sub.add_parser("pending", help="list nets still eligible for autorouting after power copper is locked")
    pending.add_argument("--board", type=Path, required=True)
    pending.add_argument("--rules", type=Path, required=True)

    tiles = sub.add_parser("tiles", help="split footprint origins into review tiles")
    tiles.add_argument("--board", type=Path, required=True)
    tiles.add_argument("--rows", type=int, required=True)
    tiles.add_argument("--cols", type=int, required=True)

    args = parser.parse_args(argv)
    try:
        if args.command == "ipc2221":
            for label, value in (
                ("current-a", args.current_a),
                ("temp-rise-c", args.temp_rise_c),
                ("copper-um", args.copper_um),
            ):
                _positive(value, label)
            return _emit(
                _rounded_calc(args.current_a, args.temp_rise_c, args.copper_um, args.external),
                0,
            )
        if args.command == "tiles":
            board = load_board(args.board)
            return _emit(tile_board(board, args.rows, args.cols), 0)
        rules = load_rules(args.rules)
        board = load_board(args.board)
        if args.command == "pending":
            report = power_status(board, rules)
            return _emit(report, 0 if report["power_ready"] else 1)
        report = check_board(board, rules)
        return _emit(report, 0 if report["ok"] else 1)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return _fail_input(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
