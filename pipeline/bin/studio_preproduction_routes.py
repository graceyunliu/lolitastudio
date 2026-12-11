"""Preproduction HTTP actions registered outside the legacy UI server."""
import capability_runner
import capability_tasks
import knowledge_health_service
from studio_routes import post


SETTING_STAGES = ("build_bibles", "staging", "plan_shots")


@post("/api/capability/run")
def run_preproduction(context):
    capability = context["body"].get("capability")
    if capability not in capability_runner.PREPRODUCTION:
        return None
    if capability in SETTING_STAGES and not capability_runner.preproduction_state(context["project"])["setting"]:
        return 400, {"ok": False, "msg": "Choose Period or Modern in Story before visual planning."}
    if capability == "develop_source":      # Dec 10: Grace chooses how her story is treated; Studio never guesses it
        mode = context["body"].get("story_mode")
        if mode in capability_runner.STORY_MODES:
            capability_runner.save_story_mode(context["project"], mode)
        elif not capability_runner.preproduction_state(context["project"]).get("story_mode"):
            return 400, {"ok": False, "msg": "Choose Keep my story as written, or Suggest other directions too."}
    # Dec 10: Staging could not be started or redone while a shot plan waited for review. An earlier step can be run again then:
    # the waiting later step is set aside when the new run starts (it was made from the old one). A later step that is being made blocks it.
    order = list(capability_runner.PREPRODUCTION)
    later = [x for x in capability_runner.preproduction_state(context["project"])["stages"] if order.index(x["capability"]) > order.index(capability) and x.get("task")]
    if any(x["task"].get("status") in ("prepared", "running") for x in later):
        return 400, {"ok": False, "msg": "A later step is being made right now. Wait for it to finish, then run this step again."}
    waiting = [x["task"]["id"] for x in later if x["task"].get("status") == "needs_approval"]
    if capability == "plan_shots":
        import staging_step
        why = staging_step.plan_blocked(context["project"])
        if why:
            return 400, {"ok": False, "msg": why}
    replace = context["body"].get("replace_task")
    if replace:          # Dec 10: a staged plan Studio's check refuses can be set aside and run again from its review
        try:
            old = capability_tasks.load_task(context["project"], replace)
        except capability_tasks.CapabilityTaskError:
            old = {}
        if old.get("capability") != capability or old.get("status") != "needs_approval":
            return 400, {"ok": False, "msg": "Only the staged version of this step can be run again."}
    note = " ".join(str(context["body"].get("note") or "").split())
    revision = None
    if note:            # Dec 7: Redo with what to change; the approved version goes along so only that changes
        import os, yaml
        done = [x for x in capability_tasks.list_tasks(context["project"]) if x.get("capability") == capability and x.get("status") == "completed"]
        prev = {}
        if done:
            ref = (done[-1].get("artifact") or {}).get("path")
            path = os.path.join(capability_tasks.project_dir(context["project"]), ref or "")
            if ref and os.path.isfile(path):
                prev = yaml.safe_load(open(path, encoding="utf-8")) or {}
        revision = {"answers": [{"q": "What Grace wants changed in the approved version", "a": note}], "artifact": prev}
    def work():
        for tid in waiting:          # the later step waiting for review was made from the version being replaced
            if capability_tasks.load_task(context["project"], tid).get("status") == "needs_approval":
                capability_tasks.transition(context["project"], tid, "rejected", detail=f"set aside: {capability.replace('_', ' ')} was run again")
        if replace:      # set aside only when the new run starts; if it was approved meanwhile, nothing runs
            if capability_tasks.load_task(context["project"], replace).get("status") != "needs_approval":
                return False, "The staged plan was approved or changed before the new run started; nothing was run."
            capability_tasks.transition(context["project"], replace, "rejected", detail="set aside by Grace: run again")
        result = capability_runner.run_preproduction(context["project"], capability, revision=revision)
        return result.get("status") == "needs_approval", result.get("detail") or result.get("status") or "Capability task finished."
    task = context["enqueue"]("project", capability.replace("_", " ") + (" (revision)" if note else ""), work)
    return 200, {"ok": True, "task": task["id"], "msg": f"Studio assigned {capability.replace('_', ' ')}. The result will wait for approval."}


@post("/api/capability/apply")
def apply_preproduction(context):
    task_id = context["body"].get("task")
    if not task_id:
        return None
    task = capability_tasks.load_task(context["project"], task_id)
    if task.get("capability") not in capability_runner.PREPRODUCTION:
        return None
    result = capability_runner.approve(context["project"], task_id, confirm_props=True)
    msg = result.get("detail")
    if task.get("capability") == "build_bibles" and context.get("charrefs"):
        # Dec 10: recurring characters (animals included) get a reference candidate as soon as the bibles exist;
        # Grace approves it or uploads her own. Made inside the project budget; nothing to click.
        try:
            made = context["charrefs"]()
            if made.get("msg") and "No new" not in made["msg"]:
                msg = (msg or "Approved.") + (" " if made.get("ok") else " No reference candidate was made: ") + made["msg"]
        except Exception:
            pass
    # Dec 11: a staging step reopened for one scene re-plans that scene's shots by itself once Grace approves it (only when a plan exists).
    reopened = (task.get("inputs") or {}).get("reopened_scene")
    if task.get("capability") == "staging" and reopened and any(t.get("capability") == "plan_shots" for t in capability_tasks.list_tasks(context["project"])):
        def replan(sid=str(reopened)):
            try:
                capability_runner.replan_scene(context["project"], sid, "")
            except capability_tasks.CapabilityTaskError as exc:
                return False, str(exc)
            return True, "Shot plan: scene " + sid + " re-planned."
        context["enqueue"]("project", "shot plan: re-plan one scene", replan)
        return 200, {"ok": True, "task": task_id, "msg": (msg or "Approved.") + f" The shots of scene {reopened} are being re-planned."}
    # Dec 8: an approved step starts the next one by itself (Grace: stop only when something goes wrong).
    # These four steps are text only and spend nothing; a failed step stops the chain and shows "Try again".
    try:
        state = capability_runner.preproduction_state(context["project"])
        nxt = state.get("next")
        busy = any(x.get("task") and x["task"].get("status") in ("prepared", "running", "needs_approval") for x in state.get("stages", []))
        if nxt and not busy and (nxt not in SETTING_STAGES or state["setting"]):
            def work(nxt=nxt):
                r = capability_runner.run_preproduction(context["project"], nxt)
                return r.get("status") == "needs_approval", r.get("detail") or r.get("status") or "Capability task finished."
            context["enqueue"]("project", nxt.replace("_", " "), work)
            msg = (msg or "Approved.") + " The next step has started."
    except Exception:
        pass
    return 200, {"ok": True, "task": task_id, "msg": msg}


@post("/api/staging/approve-scene")
def approve_staging_scene(context):
    """Grace approves one scene's staging sheet. Only she can; Studio records who and when."""
    import staging_step
    body = context["body"]
    if not body.get("task") or not body.get("scene"):
        return 400, {"ok": False, "msg": "Choose a scene to approve."}
    try:
        entry = staging_step.approve_scene(context["project"], body["task"], body["scene"], who="grace")
    except capability_tasks.CapabilityTaskError as exc:
        return 400, {"ok": False, "msg": str(exc)}
    return 200, {"ok": True, "scene": entry["id"], "msg": "Scene approved."}


@post("/api/staging/change-scene")
def change_staging_scene(context):
    """Grace's words for one scene: the Staging director redoes only that scene and it comes back here."""
    import staging_step
    body = context["body"]
    words = " ".join(str(body.get("note") or "").split())
    if not body.get("task") or not body.get("scene") or not words:
        return 400, {"ok": False, "msg": "Write what to change in this scene."}
    task_id, scene = body["task"], body["scene"]
    def work():
        try:
            staging_step.change_scene(context["project"], task_id, scene, words)
        except capability_tasks.CapabilityTaskError as exc:
            return False, str(exc)
        return True, "Scene redone."
    queued = context["enqueue"]("project", "staging: change one scene", work)
    return 200, {"ok": True, "task": queued["id"], "msg": "The Staging director is redoing this scene. Reopen the review in a minute."}


def _scene_fix(context, label, call):
    body = context["body"]
    words = " ".join(str(body.get("note") or "").split())
    scene = body.get("scene")
    if not scene:
        return 400, {"ok": False, "msg": "Choose a scene."}

    def work():
        try:
            call(context["project"], scene, words)
        except capability_tasks.CapabilityTaskError as exc:
            return False, str(exc)
        return True, label + " done."
    queued = context["enqueue"]("project", label, work)
    return 200, {"ok": True, "task": queued["id"], "msg": label.capitalize() + " has started. Reopen the review when it is done."}


@post("/api/staging/reopen-scene")
def reopen_staging_scene(context):
    """Dec 11 (Grace): change one scene of an approved Staging step. A new step opens with only that scene waiting for her."""
    import staging_step
    if not " ".join(str(context["body"].get("note") or "").split()):
        return 400, {"ok": False, "msg": "Write what to change in this scene."}
    return _scene_fix(context, "staging: change one scene", staging_step.reopen_scene)


@post("/api/plan/replan-scene")
def replan_plan_scene(context):
    """Dec 11 (Grace): re-plan only the shots of one scene."""
    return _scene_fix(context, "shot plan: re-plan one scene", capability_runner.replan_scene)


@post("/api/capability/revise")
def revise_preproduction(context):
    body = context["body"]
    task_id = body.get("task")
    if not task_id:
        return 400, {"ok": False, "msg": "Choose a staged capability task."}
    task = capability_tasks.load_task(context["project"], task_id)
    capability = task.get("capability")
    if capability not in capability_runner.PREPRODUCTION:
        return None
    def work():
        result = capability_runner.revise_preproduction(context["project"], task_id, body.get("answers") or [])
        return result.get("status") == "needs_approval", result.get("detail") or result.get("status") or "Revision finished."
    queued = context["enqueue"]("project", f"revise {capability.replace('_', ' ')}", work)
    return 200, {"ok": True, "task": queued["id"], "msg": "Studio is revising the artifact around your answers. It will return here for review."}


@post("/api/preproduction/direction")
def choose_direction(context):
    body = context["body"]
    task = body.get("task")
    direction = body.get("direction")
    if not task or not direction:
        return 400, {"ok": False, "msg": "Choose a story direction."}
    result = capability_runner.approve_source_direction(
        context["project"], task, direction, body.get("remix_note") or "", setting=body.get("setting"))
    return 200, {"ok": True, "task": task, "msg": result.get("detail")}


@post("/api/preproduction/setting")
def save_setting(context):
    setting = context["body"].get("setting")
    if setting not in ("period", "modern"):
        return 400, {"ok": False, "msg": "Choose Period or Modern."}
    capability_runner.save_project_setting(context["project"], setting)
    return 200, {"ok": True, "msg": "Project setting saved."}


@post("/api/knowledge-health")
def knowledge_health(context):
    force = bool(context["body"].get("refresh"))
    return 200, {"ok": True, "report": knowledge_health_service.report(force=force)}
