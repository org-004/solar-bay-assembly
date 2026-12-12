#!/usr/bin/env python3
"""A scorecard's gates with their limits and verdicts (task 453), for every Python reader of a card.

A gate whose limit is a rule of layout/gate_rules.json (check_rows_failed, mass_in_transit_kg,
transit_load_a_kg, transit_load_b_kg, s_per_module) is written into a card with its figure only; its limit, its
sense ("holds") and its verdict are made here, from the rules, where the card is read (as layout/gate_rules.h
does in C++). A card written before task 453 holds them: they are replaced by the rule's. The gates whose limit
is the layout's or the arms' (least_clearance_m, least_work_clearance_m, motor_torque_ratio) keep it in the card.
Standard library only.
"""

import json
import os

RULES = "layout/gate_rules.json"


def rules_of(text):
    """{gate name: {"holds", "limit", "rule"}} of the rules file's text; {} for None."""
    return json.loads(text)["gates"] if text else {}


def rules(root):
    """The rules of the tree at root; a tree without them (a test's scratch tree) takes this code's own."""
    path = os.path.join(root, RULES)
    if not os.path.isfile(path):
        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), RULES
        )
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return rules_of(f.read())


def holds(sense, figure, limit):
    if figure is None or limit is None:
        return False
    if sense == "<":
        return figure < limit
    if sense == ">=":
        return figure >= limit
    return figure <= limit


def gates(card, rules_):
    """The card's gates, each a copy with "limit", "holds" and "pass" (and "rule" for a ruled gate)."""
    out = []
    for g in card.get("gates") or []:
        g = dict(g)
        r = rules_.get(g.get("name"))
        if r is not None:
            g.update(
                limit=r["limit"],
                holds=r["holds"],
                rule=r["rule"],
                **{"pass": holds(r["holds"], g.get("figure"), r["limit"])},
            )
        else:
            g.setdefault("pass", False)
        out.append(g)
    return out


def failing(card, rules_):
    """The names of the gates the card fails."""
    return [g["name"] for g in gates(card, rules_) if not g["pass"]]
