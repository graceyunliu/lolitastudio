"""Story concept drafts (Stage E, Grace, Dec 10 2026): the Showrunner drafts cards from her modern references; she
approves each one before it joins kb/story/concepts. Routes registered outside the legacy UI server."""
import approvals
import story_concepts
from studio_routes import post


@post("/api/story-concepts")
def concepts_state(context):
    return 200, {"ok": True, **story_concepts.summary()}


@post("/api/story-concepts/draft")
def concepts_draft(context):
    now = story_concepts.summary()
    if now["waiting"]:
        return 400, {"ok": False, "msg": "Decide on the cards still waiting before Studio drafts more."}
    if now["drafting"]:
        return 400, {"ok": False, "msg": "The Showrunner is already drafting a batch."}

    def work():
        try:
            state = story_concepts.draft()
        except (ValueError, RuntimeError) as exc:
            return False, str(exc)
        n = (state.get("last_batch") or {}).get("cards", 0)
        return True, f"The Showrunner drafted {n} story concept card{'' if n == 1 else 's'}. Each waits for you."
    task = context["enqueue"]("project", "draft story concepts", work)
    return 200, {"ok": True, "task": task["id"], "msg": "The Showrunner is reading your modern references. The cards come back here for you to approve one by one."}


@post("/api/story-concepts/decide")
def concepts_decide(context):
    body = context["body"]
    ok, msg = story_concepts.decide(story_concepts.ROOT, body.get("id"), body.get("decision"), approvals.of(body), body.get("note") or "")
    return (200 if ok else 400), {"ok": ok, "msg": msg}
