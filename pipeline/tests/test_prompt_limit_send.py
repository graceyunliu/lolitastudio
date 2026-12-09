#!/usr/bin/env python3
"""A beat whose approved prompt is over the provider's limit is not sent; Studio hands it back to the Seedance engineer
(Dec 7, 罗真与杨也 G10: a 4,977-character prompt went to Dreamina, which takes 4,000, and failed). No paid call, no Claude call."""
import os, sys, tempfile, time
from unittest.mock import patch
import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)
import ui, lgc, capability_runner

RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))

def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    yaml.safe_dump(value, open(path, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)

def main():
    root = tempfile.mkdtemp(prefix="promptlimit-"); lgc.PROJ = root; pid = "fx"; d = os.path.join(root, pid)
    write(os.path.join(d, "project.yaml"), {"project": {"title": "Fixture", "aspect_ratio": "16:9", "video_model": "seedance_dreamina"}})
    write(os.path.join(d, "shots.yaml"), {"shots": [{"id": "S01"}]})
    write(os.path.join(d, "source", "script-spec.yaml"), {"beats": []})
    prov = {"task": "task_x"}
    write(os.path.join(d, "groups.yaml"), {"groups": [
        {"id": "G1", "shots": ["S01"], "model": "seedance_dreamina", "prompt": "镜" * 4977, "prompt_provenance": prov},
        {"id": "G2", "shots": ["S01"], "model": "seedance_dreamina", "prompt": "镜" * 900, "prompt_provenance": prov}]})
    started, sent = [], []
    ui._task = lambda pid_, shot, kind, what, est, fn: started.append((shot, what)) or {"id": "t" + shot}
    ui.capability_tasks.list_tasks = lambda pid_: []
    ui._cli = lambda args, timeout: sent.append(args) or (0, "submitted")
    def spend(beat):
        body = {"kind": "beat", "beat": beat, "model": "seedance_dreamina", "token": "tok" + beat}
        ui.TOKENS["tok" + beat] = (time.time() + 60, ui._sig(body), pid, 0)
        # This fixture exercises prompt limits after the story check has passed.
        with patch.object(ui.story_review, "blocker", return_value=""):
            return ui.spend_now(pid, body)
    r = spend("G1")
    check("an over-limit prompt is not sent", not r["ok"] and not sent, r)
    check("the refusal says why and what happens next", "4977" in r["msg"] and "4000" in r["msg"] and "Seedance engineer" in r["msg"], r["msg"])
    check("the engineer gets a shortening task", started and started[0][0] == "G1" and "provider limit" in started[0][1], started)
    g = next(x for x in lgc.load_groups(d) if x["id"] == "G1")
    check("the beat is marked for revision with the reason", "4000" in str((g.get("revision_required") or {}).get("reason")), g.get("revision_required"))
    started.clear(); sent.clear()
    r = spend("G2")
    check("a prompt within the limit still goes out", r["ok"] and [w for _, w in started] == ["submit beat G2"], (r, started))
    g1 = next(x for x in lgc.load_groups(d) if x["id"] == "G1")
    groups = lgc.load_groups(d); g1 = next(x for x in groups if x["id"] == "G1")
    ui._assign_revision(pid, d, groups, g1, {"reason": "Remove the routing notes."}, "after it was sent back")
    rr = next(x for x in lgc.load_groups(d) if x["id"] == "G1")["revision_required"]["reason"]
    check("a send-back keeps the earlier reason", rr.startswith("Remove the routing notes.") and "4000" in rr, rr)
    # Dec 7: the prompt check behind approval and the review window
    pp = capability_runner.prompt_problems
    check("a clean prompt passes the check", pp("镜头固定，85mm，桌面高度。图片1中的女人站在门口，暖色台灯从左侧打亮她的手。" * 6, 4000) == [])
    dirty = "模型：seedance_dreamina（17 credits/秒，rules/models.yaml）。本版修复上一版。图片1 = masters/杨也_ref.png"
    found = " ".join(pp(dirty, 4000))
    check("routing, credits, paths, file names and revision notes are all caught",
          all(w in found for w in ("credits", "model routing", "file names or paths", "image or video file names", "revision history")), found)
    check("a dummy answer is caught", any("only 4 characters" in x for x in pp("test", 4000)), pp("test", 4000))
    sm = capability_runner._send_mode
    check("the engineer is told the start still is frame one", "frame one" in sm({"anchor": "S10"}) and "{_send_mode(group, directory)}" in open(capability_runner.__file__).read())
    check("a chained beat and a reference beat are described as such", "last frame of the previous" in sm({"start": "chain"}) and "no first frame" in sm({"input_mode": "reference_images"}))
    check("length over the limit is caught", "4000" in " ".join(pp("镜" * 4100, 4000)))
    print(f"{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    sys.exit(0 if all(RESULTS) else 1)

if __name__ == "__main__":
    main()
