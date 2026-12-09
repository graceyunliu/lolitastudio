"""What a master image is for, in words the image and video models get (2026-11-28, Grace 02:17).

A master of kind "character" was always described as "this person's face, hair and costume", so the phoenix and fox
sheets of jiuweihu4 were sent to Dreamina as people. is_creature() tells a creature master from a person, and role()
gives the right words. Used by bin/videogen.py (Dreamina reference labels), bin/images.py (API stills) and
bin/stillsjob.py (ChatGPT job). No imports from Studio.
"""
import os, re

CREATURE_KINDS = ("creature", "animal", "beast", "monster")
CREATURE_WORDS = {"fox", "phoenix", "dragon", "qilin", "kirin", "beast", "creature", "bird", "cat", "kitten", "dog", "tiger", "horse",
                  "wolf", "crane", "deer", "snake", "serpent", "fish", "koi", "rabbit", "monster", "qiongqi", "luan", "fenghuang",
                  "bear", "lion", "owl", "eagle", "hawk", "butterfly", "moth", "cicada", "turtle", "tortoise", "ox", "bull", "goat",
                  "sheep", "pig", "boar", "monkey", "ape", "ninetail", "baihu", "qinglong", "zhuque", "xuanwu"}
CREATURE_ZH = ("狐", "凤", "凰", "龙", "麒麟", "兽", "猫", "鸟", "鹤", "虎", "狼", "蛇", "鱼", "穷奇", "鸾", "鹿", "马", "犬", "兔", "龟", "蝶")
PERSON_ROLE = "keep this person's face, hair and costume exactly"
GROUP_ROLE = "keep these people's faces, hair, costumes and how big they are next to each other exactly"
GROUP_WORDS = {"couple", "pair", "group", "two", "trio", "family", "duo"}
CREATURE_ROLE = "keep this creature's look exactly"
PAIR_ROLE = "height, build and clothes only: keep how tall each person is next to the other, their build and what they wear; not their faces, pose or the background"   # kind: pair (a height and build chart, 2026-12-08)


def is_creature(m):
    """True for a master that is not a person: kind creature/animal/beast/monster, person: false, a species that is not
    human, or an id, name or file name made of creature words (fox, phoenix, 凤 ...). A kind other than character
    (set, prop, look ...) is never a creature."""
    if not isinstance(m, dict):
        return False
    kind = str(m.get("kind") or "character").strip().lower()
    if kind in CREATURE_KINDS:
        return True
    if kind != "character":
        return False
    if m.get("person") is False or m.get("creature") is True:
        return True
    sp = str(m.get("species") or "").strip().lower()
    if sp and sp not in ("human", "person", "people", "man", "woman", "人"):
        return True
    for key in ("id", "name", "file"):
        v = str(m.get(key) or "")
        if not v:
            continue
        b = os.path.splitext(os.path.basename(v))[0].lower()
        toks = set(re.split(r"[^a-z0-9]+", b))
        if toks & CREATURE_WORDS or any(w in b for w in CREATURE_ZH):
            return True
        if any(w in b for w in ("spirit_beast", "spirit-beast", "nine_tailed", "nine-tailed")):
            return True
    return False


def role(m, table):
    """The role words for master m from a kind table (character, set, prop, reference, look); a creature gets
    CREATURE_ROLE, or table["creature"] when the table has its own."""
    kind = str((m or {}).get("kind") or "character").strip().lower()
    if kind == "pair":
        return table.get("pair") or PAIR_ROLE
    if is_creature(m):
        return table.get("creature") or CREATURE_ROLE
    if kind == "character" and any(set(re.split(r"[^a-z0-9]+", os.path.splitext(os.path.basename(str((m or {}).get(k) or "")))[0].lower())) & GROUP_WORDS
                                   for k in ("id", "file")):
        return table.get("group") or GROUP_ROLE
    return table.get(kind, table.get("reference", "reference"))
