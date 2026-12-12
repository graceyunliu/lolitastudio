"""Dec 12: a dialogue project's cut must not pick up a lone song file on its own (Grace: no music under dialogue)."""
import os, sys, inspect
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import autoedit

ok = bad = 0
def check(name, cond):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAIL", name)

check("dialogue project is dialogue", autoedit.is_dialogue({"project": {"modules": ["character_continuity", "dialogue"]}}))
check("music video is not dialogue", not autoedit.is_dialogue({"project": {"modules": ["character_continuity"]}}))
check("no modules is not dialogue", not autoedit.is_dialogue({}))
src = inspect.getsource(autoedit)
i = src.index("c = song_candidates(d, media)\n        if len(c) == 1:")
check("auto song pick is skipped for dialogue", "not is_dialogue(p)" in src[i - 200:i])
check("music bank still off for dialogue", not autoedit.bank_enabled({"project": {"modules": ["dialogue"]}}))
print(f"{ok} passed, {bad} failed")
sys.exit(1 if bad else 0)
