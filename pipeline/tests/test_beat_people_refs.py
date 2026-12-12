#!/usr/bin/env python3
"""Dec 12 (tester): a person whose approved picture goes with a Dreamina take is not 'missing' from the start frame,
whether the picture is filed under her bible name or under a Latin id with `character:`."""
import os, sys, inspect
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import lgc

ok = bad = 0
def check(name, cond):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAIL", name)

p = {"masters": [
    {"id": "luozhen", "character": "罗真", "approved": True, "file": "masters/luozhen.png"},
    {"id": "yangye", "cast": ["杨也"], "approved": True, "file": "masters/yangye.png"},
    {"id": "奶牛猫", "approved": True, "file": "masters/cat.png"},
    {"id": "draft", "character": "路人", "approved": False, "file": "masters/x.png"},
    {"id": "nofile", "character": "某人", "approved": True},
]}
r = lgc.referenced_people(p)
check("character name counts", "罗真" in r)
check("cast name counts", "杨也" in r)
check("id still counts", "luozhen" in r and "奶牛猫" in r)
check("unapproved picture does not count", "路人" not in r)
check("picture without a file does not count", "某人" not in r)
check("no masters", lgc.referenced_people({}) == set())
src = inspect.getsource(lgc.group_info)
check("group_info uses it", "referenced_people(p)" in src)
print(f"{ok} passed, {bad} failed")
sys.exit(1 if bad else 0)
