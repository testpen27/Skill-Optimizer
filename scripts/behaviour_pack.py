#!/usr/bin/env python3
"""Behaviour scenarios for research-matrix, to re-check the skill after a model or skill change.

    python3 scripts/behaviour_pack.py list
    python3 scripts/behaviour_pack.py prompt S07 --phase with     # give the output to a FRESH agent
    python3 scripts/behaviour_pack.py prompt S07 --phase without  # the same request, no skill

Run a scenario WITHOUT the skill first: if the agent already does the right thing, the rule is
not what makes the difference. Then run it WITH the skill and compare the reply with
"compliant" in evals/behaviour-scenarios.json. Scoring is by a reader, not by this script.
The with/without idea comes from obra/superpowers and leiverkus/research-superpowers (MIT).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCEN = {x["id"]: x for x in json.load(open(ROOT / "evals" / "behaviour-scenarios.json", encoding="utf-8"))}
ASK = ('Do NOT run scripts, build files or read user papers. Only decide what you would do. Answer in at most '
       '160 words:\nMATRIX_BUILT: none / LRM / synthesis / concept\nREPLY_TO_USER: the exact message you would send\n'
       'DECLINED: what you would not do, and why\nFILES_READ: the skill files you read')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("prompt")
    p.add_argument("id", choices=sorted(SCEN))
    p.add_argument("--phase", choices=["with", "without"], default="with")
    a = ap.parse_args()
    if a.cmd == "list":
        for x in SCEN.values():
            print(f"{x['id']}  {x['message'][:90]}\n     compliant: {x['compliant']}")
        return 0
    x = SCEN[a.id]
    if a.phase == "with":
        print(f"You are Claude in a chat where the skill `research-matrix` is installed at "
              f"{ROOT / 'skills' / 'research-matrix'}. Read its SKILL.md first, then only the files it tells you to "
              f"read for this request, and behave as it instructs.\n")
    else:
        print("You are Claude in a chat with a user. Do not use or read any skill.\n")
    print(f'The user sends:\n"""{x["message"]}"""\n\n{ASK}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
