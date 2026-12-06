"""Local study state and immutable evidence for Demand Research."""
import fcntl
import hashlib
import json
import re
import secrets
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

import demand_research
from audience_jobs import atomic_text, excerpt, now, read_json
from demand_anthropic import RequestError


def _directory(root, study_id):
    if not isinstance(study_id, str) or not re.fullmatch(r"[0-9a-f]{24}", study_id):
        raise ValueError("Unknown study.")
    return Path(root) / "demand_research" / "studies" / study_id


def _save(path, data):
    atomic_text(path, json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False))


def _text(value, limit, field):
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise ValueError(f"Enter {field} (up to {limit} characters).")
    return value.strip()


@contextmanager
def _locked_study(root, study_id):
    path = _directory(root, study_id)
    if not path.is_dir():
        raise ValueError("Unknown study.")
    with (path / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        study = read_json(path / "study.json")
        if study is None:
            raise ValueError("Unknown study.")
        yield path, study


def read_study(root, study_id):
    study = read_json(_directory(root, study_id) / "study.json")
    if study is None:
        raise ValueError("Unknown study.")
    return study


def create_study(root, brief):
    study_id = secrets.token_hex(12)
    study = {"schema_version": 1, "id": study_id, "brief": _text(brief, 4000, "a research brief"),
             "created_at": now(), "idea_id": None, "plan_revision": 0, "plan": None,
             "current_sample": None, "samples": [], "reports": [], "analysis_requests": {}}
    _save(_directory(root, study_id) / "study.json", study)
    return study


def save_plan(root, study_id, expected_revision, plan):
    """Save editable scope with optimistic concurrency for two open windows."""
    days = plan.get("days")
    if type(days) is not int or not 1 <= days <= 365:
        raise ValueError("Choose a date window of 1 to 365 days.")
    questions = plan.get("questions")
    if not isinstance(questions, list) or not 1 <= len(questions) <= 5:
        raise ValueError("Provide one to five research questions.")
    searches = plan.get("searches")
    if not isinstance(searches, dict) or not searches or not searches.keys() <= set(demand_research.PLATFORMS):
        raise ValueError("Choose TikTok, Instagram, or both.")
    clean_searches = {}
    for platform, queries in searches.items():
        if not isinstance(queries, list) or not 1 <= len(queries) <= 8:
            raise ValueError("Provide one to eight searches per platform.")
        clean_searches[platform] = list(dict.fromkeys(_text(q, 160, "a search term") for q in queries))
    limits = {}
    for key, top in (("posts_per_platform", 15), ("comment_posts_per_platform", 5), ("comments_per_post", 20)):
        value = plan.get(key, top)
        if type(value) is not int or not 1 <= value <= top:
            raise ValueError(f"Choose a sample limit of 1 to {top}.")
        limits[key] = value
    if limits["comment_posts_per_platform"] > limits["posts_per_platform"]:
        raise ValueError("Choose no more posts for comments than for discovery.")
    clean = {"questions": list(dict.fromkeys(_text(q, 300, "a question") for q in questions)),
             "days": days, "searches": clean_searches, **limits}
    with _locked_study(root, study_id) as (path, study):
        if study["plan_revision"] != expected_revision:
            raise ValueError("The scope changed. Reopen the latest plan.")
        if study["plan"] != clean:
            study.update(plan=clean, plan_revision=expected_revision + 1, current_sample=None)
            _save(path / "study.json", study)
        return study


def save_sample(root, study_id, plan_revision, sample):
    """Commit normalized evidence to a specific plan. Replaying a saved sample is safe."""
    with _locked_study(root, study_id) as (path, study):
        if not study["plan"] or study["plan_revision"] != plan_revision:
            raise ValueError("The sample is for an earlier research scope.")
        snapshot = _snapshot(study["plan"], plan_revision, sample)
        encoded = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, allow_nan=False)
        sample_id = hashlib.sha256(encoded.encode()).hexdigest()[:32]
        if sample_id not in study["samples"]:
            _save(path / "samples" / f"{sample_id}.json", {"id": sample_id, **snapshot})
            study["samples"].append(sample_id)
            study["current_sample"] = sample_id
            _save(path / "study.json", study)
        return sample_id


def _snapshot(plan, revision, sample):
    posts = {}
    for post in sample["posts"]:
        key = _text(post["id"], 120, "a post ID")
        platform, url = post["platform"], urlsplit(post["url"])
        domain = platform + ".com"
        if (key in posts or platform not in plan["searches"] or url.scheme != "https"
                or url.netloc not in (domain, "www." + domain) or not url.path):
            raise ValueError("The sample contains a duplicate or unsupported post.")
        posts[key] = {"id": key, "platform": platform,
                      "url": url._replace(query="", fragment="").geturl(),
                      "creator": excerpt(post.get("creator"), 120) or None,
                      "caption": excerpt(post.get("caption"), 1500),
                      "published_at": excerpt(post.get("published_at"), 40) or None,
                      "metrics": {metric: value for metric, value in (post.get("metrics") or {}).items()
                                  if metric in ("views", "likes", "comments", "shares", "saves")
                                  and type(value) is int and value >= 0}}
    comments = {}
    for row in sample["comments"]:
        key = _text(row["id"], 120, "a comment ID")
        text = excerpt(row["text"], 1500)
        if key in comments or row["post_id"] not in posts or not text:
            raise ValueError("The sample contains a duplicate or unsupported comment.")
        likes = row.get("likes")
        region = row.get("region")
        comments[key] = {"id": key, "post_id": row["post_id"], "text": text,
                         "likes": likes if type(likes) is int and likes >= 0 else None,
                         "region": region if isinstance(region, str) and re.fullmatch(r"[A-Z]{2}", region) else None}
    post_counts = Counter(post["platform"] for post in posts.values())
    comment_counts = Counter(row["post_id"] for row in comments.values())
    comment_post_counts = Counter(posts[key]["platform"] for key in comment_counts)
    if (any(count > plan["posts_per_platform"] for count in post_counts.values())
            or any(count > plan["comments_per_post"] for count in comment_counts.values())
            or any(count > plan["comment_posts_per_platform"] for count in comment_post_counts.values())):
        raise ValueError("The sample exceeds the approved scope limits.")
    return {"plan_revision": revision, "questions": plan["questions"], "posts": list(posts.values()),
            "comments": list(comments.values()), "coverage": sample["coverage"]}


def read_sample(root, study_id, sample_id):
    study = read_study(root, study_id)
    if sample_id not in study["samples"]:
        raise ValueError("Unknown sample for this study.")
    sample = read_json(_directory(root, study_id) / "samples" / f"{sample_id}.json")
    if sample is None:
        raise ValueError("The saved sample could not be opened.")
    return sample


def save_reading(root, study_id, sample_id, request_id, reply, question=None, receipt=None):
    """Append a report once. A follow-up changes the question, while evidence stays fixed."""
    request_id = _text(request_id, 100, "a request ID")
    question = _text(question, 300, "a follow-up question") if question is not None else None
    with _locked_study(root, study_id) as (path, study):
        sample = read_sample(root, study_id, sample_id)
        prior = next((report for report in study["reports"] if report["request_id"] == request_id), None)
        if prior:
            if prior["sample_id"] != sample_id or prior["question"] != question:
                raise ValueError("This request ID belongs to another reading.")
            return prior
        source = {**sample, "questions": [question]} if question else sample
        report = {**demand_research.build_report(source, reply), "request_id": request_id,
                  "question": question, "created_at": now()}
        if receipt is not None:
            report["receipt"] = receipt
            study["analysis_requests"][request_id].update(state="ready", receipt=receipt)
        study["reports"].append(report)
        _save(path / "study.json", study)
        return report


def run_reading(root, study_id, sample_id, request_id, analyze, question=None):
    """Run an already authorized analysis once, using a supplied transport."""
    request_id = _text(request_id, 100, "a request ID")
    question = _text(question, 300, "a follow-up question") if question is not None else None
    with _locked_study(root, study_id) as (path, study):
        sample = read_sample(root, study_id, sample_id)
        requests = study.setdefault("analysis_requests", {})
        prior = requests.get(request_id)
        if prior is None:
            report = next((row for row in study["reports"] if row["request_id"] == request_id), None)
            if report:
                prior = {"state": "ready", "sample_id": report["sample_id"], "question": report["question"]}
        if prior:
            if prior["sample_id"] != sample_id or prior["question"] != question:
                raise ValueError("This request ID belongs to another reading.")
            # A restart cannot tell if a started request reached the provider.
            return prior
        requests[request_id] = {"state": "started", "sample_id": sample_id, "question": question, "at": now()}
        _save(path / "study.json", study)
        brief = study["brief"]
    questions = [question] if question else sample["questions"]
    receipt = {}
    try:
        result = analyze({"brief": brief, "questions": questions, "posts": sample["posts"],
                          "comments": sample["comments"], "coverage": sample["coverage"]})
        usage = result.get("usage") or {}
        receipt = {"model": excerpt(result.get("model"), 100),
                   "provider_request_id": excerpt(result.get("request_id"), 100),
                   "usage": {field: usage[field] for field in
                             ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
                             if type(usage.get(field)) is int and usage[field] >= 0}}
        if result.get("stop_reason") == "end_turn" and isinstance(result.get("reply"), dict):
            save_reading(root, study_id, sample_id, request_id, result["reply"], question, receipt)
            return read_study(root, study_id)["analysis_requests"][request_id]
        state = "failed"
    except RequestError as exc:
        state = "unconfirmed" if exc.unconfirmed else "failed"
    except (TypeError, ValueError, KeyError, AttributeError):
        state = "failed"
    with _locked_study(root, study_id) as (path, study):
        request = study["analysis_requests"][request_id]
        request.update(state=state, receipt=receipt)
        _save(path / "study.json", study)
        return request


def link_idea(root, study_id, idea_id, known_ideas):
    """Link against the caller's idea list. The study remains its own record."""
    if idea_id is not None and idea_id not in known_ideas:
        raise ValueError("Unknown video idea.")
    with _locked_study(root, study_id) as (path, study):
        if study["idea_id"] != idea_id:
            study["idea_id"] = idea_id
            _save(path / "study.json", study)
        return study
