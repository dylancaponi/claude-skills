#!/usr/bin/env python3
"""Print the texts to send a friend, one bubble per block.

friend_text.py yt-transcript "pulls the transcript from any YouTube video" --try "summarize this video"

DESCRIPTION starts with a verb like "pulls", because it follows "a Claude skill that".
--needs TEXT   something the friend must have, for example "a Gemini API key"
--sentence     one plain request to paste in place of the two commands
--json         a JSON list of bubbles
"""
import argparse
import json
import re
import sys
from pathlib import Path

CONFIG = Path.home() / ".config" / "send-skill" / "config.json"
if not CONFIG.is_file():
    sys.exit("send-skill is not set up yet. Follow the Setup section in SKILL.md.")
_cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
REPO, MARKET = _cfg["repo"], _cfg["marketplace"]


def bubbles(name, desc, try_it, needs, sentence):
    need = f"Claude Code on your computer and {needs}" if needs else "Claude Code on your computer"
    if sentence:
        how = "Paste this into it"
        steps = [f"Install the {name} plugin for me. Run claude plugin marketplace add {REPO} "
                 f"and then claude plugin install {name}@{MARKET}"]
    else:
        how = "Paste these in one at a time"
        steps = [f"/plugin marketplace add {REPO}", f"/plugin install {name}@{MARKET}"]
    ask = f'say "{try_it}"' if try_it else f"ask it how to use the {name} skill"
    return [f"Made a Claude skill that {desc.strip().rstrip('.')}", f"You need {need}. {how}", *steps,
            f"Then start a new chat and {ask}"]


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("name")
p.add_argument("description")
p.add_argument("--try", dest="try_it", default="")
p.add_argument("--needs", default="")
p.add_argument("--sentence", action="store_true")
p.add_argument("--json", action="store_true")
a = p.parse_args()
if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.name):
    sys.exit("name must be lowercase words joined by hyphens")
if not a.description.strip():
    sys.exit("description is empty")
out = bubbles(a.name, a.description, a.try_it, a.needs, a.sentence)
if any(c in b for b in out for c in "\u2014\n"):
    sys.exit("no em dashes or line breaks in the text")
print(json.dumps(out, indent=1) if a.json else "\n\n".join(out))
