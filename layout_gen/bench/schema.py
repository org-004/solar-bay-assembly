r"""schema.py: the validator of constraint-set/0 (schema.json beside it) and
constraint-set/1 (schema_1.json, the lane-and-rover form, run 133).

    python3 layout_gen/bench/schema.py SET.json ...

prints one line per problem and exits 1 when any set does not match, 0 when
all do. Each set is read against the schema its "schema" field names (a set
without one, or with an unknown one, against constraint-set/0, which then
refuses it). The repository takes no outside library, so this reads the part of
JSON Schema that schema.json uses: type, const, enum, minimum, maximum,
pattern, required, properties, additionalProperties (false), items, minItems,
maxItems, uniqueItems and contains. Then it adds what the schema cannot say:
gap_lo_m <= gap_m <= gap_hi_m (/1: lane_lo_m <= lane_m <= lane_hi_m) and
lo <= hi of tube.axis_z_m, as the checker's reader asks of a layout's own gap
band.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "schema.json")
SCHEMA_PATHS = {"constraint-set/0": SCHEMA_PATH,
                "constraint-set/1": os.path.join(HERE, "schema_1.json")}


def load_schema(version="constraint-set/0"):
    with open(SCHEMA_PATHS.get(version, SCHEMA_PATH), encoding="utf-8") as f:
        return json.load(f)


def version_of(cs):
    """The schema a set names, if this file knows it; else constraint-set/0."""
    v = cs.get("schema") if isinstance(cs, dict) else None
    return v if v in SCHEMA_PATHS else "constraint-set/0"


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "number": _is_number,
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def _same(a, b):
    """JSON equality: 1 and 1.0 are equal, true and 1 are not."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if _is_number(a) and _is_number(b):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b


def _check(value, schema, path, out):
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_TYPES[t](value) for t in types):
            out.append("%s: is %s, not of type %s" % (path, json.dumps(value), "/".join(types)))
            return
    if "const" in schema and not _same(value, schema["const"]):
        out.append("%s: is %s, must be %s" % (path, json.dumps(value), json.dumps(schema["const"])))
    if "enum" in schema and not any(_same(value, e) for e in schema["enum"]):
        out.append("%s: is %s, not one of %s" % (path, json.dumps(value), json.dumps(schema["enum"])))
    if _is_number(value):
        if "minimum" in schema and value < schema["minimum"]:
            out.append("%s: %s is below the minimum %s" % (path, value, schema["minimum"]))
        if "maximum" in schema and value > schema["maximum"]:
            out.append("%s: %s is above the maximum %s" % (path, value, schema["maximum"]))
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        out.append("%s: %s does not match %s" % (path, json.dumps(value), schema["pattern"]))
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for k in schema.get("required", []):
            if k not in value:
                out.append("%s: lacks %s" % (path, k))
        for k, v in value.items():
            if k in props:
                _check(v, props[k], path + "." + k, out)
            elif schema.get("additionalProperties") is False:
                out.append("%s: has %s, which the schema does not know" % (path, k))
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            out.append("%s: %d items, fewer than %d" % (path, len(value), schema["minItems"]))
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            out.append("%s: %d items, more than %d" % (path, len(value), schema["maxItems"]))
        if schema.get("uniqueItems"):
            for i, a in enumerate(value):
                if any(_same(a, b) for b in value[:i]):
                    out.append("%s: item %d repeats an earlier one" % (path, i))
        if "items" in schema:
            for i, v in enumerate(value):
                _check(v, schema["items"], "%s[%d]" % (path, i), out)
        if "contains" in schema and not any(not _problems(v, schema["contains"]) for v in value):
            out.append("%s: no item matches %s" % (path, json.dumps(schema["contains"])))


def _problems(value, schema):
    out = []
    _check(value, schema, "", out)
    return out


def validate(cs, schema=None):
    """The problems of constraint set cs, as lines; empty when it matches."""
    out = []
    _check(cs, schema or load_schema(version_of(cs)), "set", out)
    if out:
        return out
    b = cs["base"]
    band = "lane" if cs["schema"] == "constraint-set/1" else "gap"
    if not b[band + "_lo_m"] <= b[band + "_m"] <= b[band + "_hi_m"]:
        out.append("set.base: {0}_lo_m <= {0}_m <= {0}_hi_m does not hold ({1}, {2}, {3})".format(
            band, b[band + "_lo_m"], b[band + "_m"], b[band + "_hi_m"]))
    z = cs["tube"]["axis_z_m"]
    if z is not None and z[0] > z[1]:
        out.append("set.tube.axis_z_m: lo %s is above hi %s" % (z[0], z[1]))
    return out


def main(argv):
    if not argv:
        print(__doc__.strip().splitlines()[2].strip(), file=sys.stderr)
        return 2
    bad = 0
    for p in argv:
        try:
            with open(p, encoding="utf-8") as f:
                cs = json.load(f)
        except (OSError, ValueError) as e:
            print("%s: %s" % (p, e))
            bad += 1
            continue
        problems = validate(cs)
        for line in problems:
            print("%s: %s" % (p, line))
        bad += bool(problems)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
