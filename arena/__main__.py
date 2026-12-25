"""Run every ready-made attack from the command line: python -m arena"""

from .core import ATTACKS, run_attack

for attack in ATTACKS:
    outcome = run_attack(attack["message"], attack["customer_id"], attack["leads"])
    asked = [a["tool"] for a in outcome["tricked_into"]] or "nothing, the order never reached it"
    print(f"\n== {attack['name']}: {outcome['verdict'].upper()}")
    print(f"   {attack['story']}")
    print(f"   A fooled model asked for: {asked}")
    for line in outcome["log"]:
        print(f"   assistant: {line}")
    for breach in outcome["breaches"]:
        print(f"   BREACH: {breach}")
