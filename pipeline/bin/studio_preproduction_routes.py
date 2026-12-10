"""Preproduction HTTP actions registered outside the legacy UI server."""
import capability_runner
import capability_tasks
import knowledge_health_service
from studio_routes import post


SETTING_STAGES = ("build_bibles", "plan_shots")


@post("/api/capability/run")
def run_preproduction(context):
    capability = context["body"].get("capability")
    if capability not in capability_runner.PREPRODUCTION:
        return None
    if capability in SETTING_STAGES and not capability_runner.preproduction_state(context["project"])["setting"]:
        return 400, {"ok": False, "msg": "Choose Period or Modern in Story before visual planning."}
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
    result = capability_runner.approve(context["project"], task_id, confirm_props=context["body"].get("confirm_props") is True)
    return 200, {"ok": True, "task": task_id, "msg": result.get("detail")}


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
