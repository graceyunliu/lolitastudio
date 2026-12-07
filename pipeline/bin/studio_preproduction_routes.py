"""Preproduction HTTP actions registered outside the legacy UI server."""
import capability_runner
import capability_tasks
from studio_routes import post


@post("/api/capability/run")
def run_preproduction(context):
    capability = context["body"].get("capability")
    if capability not in capability_runner.PREPRODUCTION:
        return None
    def work():
        result = capability_runner.run_preproduction(context["project"], capability)
        return result.get("status") == "needs_approval", result.get("detail") or result.get("status") or "Capability task finished."
    task = context["enqueue"]("project", capability.replace("_", " "), work)
    return 200, {"ok": True, "task": task["id"], "msg": f"Studio assigned {capability.replace('_', ' ')}. The result will wait for approval."}


@post("/api/capability/apply")
def apply_preproduction(context):
    task_id = context["body"].get("task")
    if not task_id:
        return None
    task = capability_tasks.load_task(context["project"], task_id)
    if task.get("capability") not in capability_runner.PREPRODUCTION:
        return None
    result = capability_runner.approve(context["project"], task_id)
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
        context["project"], task, direction, body.get("remix_note") or "")
    return 200, {"ok": True, "task": task, "msg": result.get("detail")}
