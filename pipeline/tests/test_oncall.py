"""Grace, Nov 28: production rooms listen with the Creative director and Producer (the chair is always added);
Growth, Monetization and R&D lead are on call and come in by their topic words. Reads the real team files only."""
import os, yaml
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "team")
P = yaml.safe_load(open(os.path.join(T, "presets.yaml"), encoding="utf-8"))["presets"]
R = {s["id"]: s for s in yaml.safe_load(open(os.path.join(T, "roster.yaml"), encoding="utf-8"))["seats"]}
ok = 0; bad = 0
def check(name, cond):
    global ok, bad
    print(("PASS " if cond else "FAIL ") + name); ok += bool(cond); bad += (not cond)
check("default preset is Creative director + Producer", P["default"] == ["creative_director", "producer"])
check("business preset keeps the five leads", P["business"] == ["creative_director", "producer", "growth", "monetization", "rnd_lead"])
for sid in ("growth", "monetization", "rnd_lead"):
    check(f"{sid} is on call", R[sid].get("default") == "on_call")
    check(f"{sid} has topic words to be called in", bool(R[sid].get("forced_by")))
print(f"\n{ok} passed, {bad} failed")
