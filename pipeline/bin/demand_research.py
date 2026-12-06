"""Provider-independent selection and reporting for Demand Research.

Inputs are normalized snapshots. Comments in a snapshot are anonymous and
have an ID unique within that snapshot. Post IDs are unique across platforms.
"""
from collections import Counter

import audience
from audience_jobs import excerpt


PLATFORMS = ("tiktok", "instagram")


def comment_selection(posts, assessments, per_platform):
    """Select relevant posts that can yield comments, strongest candidates first."""
    statuses = ("relevant", "maybe", "off_topic")
    decisions = {}
    for item in assessments:
        post_id, status = item.get("post_id"), item.get("status")
        if isinstance(post_id, str) and status in statuses:
            if post_id in decisions:
                decisions[post_id] = {"status": "unreviewed", "reason": "Conflicting relevance results."}
            else:
                decisions[post_id] = {"status": status, "reason": excerpt(item.get("reason"))}
    selected = []
    alternates = []
    for platform in PLATFORMS:
        relevant = [post for post in posts if post["platform"] == platform
                    and decisions.get(post["id"], {}).get("status") == "relevant"
                    and post.get("metrics", {}).get("comments") != 0]
        # Discovery order is not a quality signal. Prefer posts with a known,
        # larger comment pool while preserving provider order when the metric
        # is unavailable or tied.
        relevant.sort(key=lambda post: -(post.get("metrics", {}).get("comments") or 0))
        unique, remainder, creators = [], [], set()
        for post in relevant:
            creator = post.get("creator")
            if creator and creator not in creators:
                creators.add(creator)
                unique.append(post["id"])
            else:
                remainder.append(post["id"])
        ranked = unique + remainder
        cap = per_platform.get(platform, 0)
        selected.extend(ranked[:cap])
        alternates.extend(ranked[cap:])
    chosen = set(selected)
    excluded = [{"post_id": post["id"], **decisions.get(post["id"], {
        "status": "unreviewed", "reason": "Relevance could not be confirmed."
    })} for post in posts if post["id"] not in chosen]
    for row in excluded:
        post = next(post for post in posts if post["id"] == row["post_id"])
        if row["status"] == "relevant" and post.get("metrics", {}).get("comments") == 0:
            row["reason"] = "Post reports no public comments."
        elif row["status"] == "relevant":
            row["reason"] = "Outside the comment sample limit."
    return {"selected": selected, "alternates": alternates, "excluded": excluded}


def _evidence(references, posts, comments, requests_only=False):
    usable = {}
    for ref in references:
        comment_id = ref.get("comment_id")
        comment = comments.get(comment_id)
        post_id = ref.get("post_id")
        if post_id not in posts or (comment_id is not None and
                                    (comment is None or comment["post_id"] != post_id)):
            return []
        quote = ref.get("quote")
        if comment_id is not None and (not isinstance(quote, str) or not quote.strip() or quote not in comment["text"]):
            return []
        if requests_only and (comment is None or ref.get("comment_role") != "request"):
            continue
        source = posts[post_id]
        item = {"post_id": post_id, "url": source["url"]}
        if comment:
            item.update(comment_id=comment_id, quote=excerpt(quote))
        usable[(post_id, comment_id)] = item
    return list(usable.values())


def build_report(sample, reply):
    posts = {row["id"]: row for row in sample["posts"]}
    comments = {row["id"]: row for row in sample["comments"]}
    by_platform = {platform: [row for row in comments.values()
                              if posts[row["post_id"]]["platform"] == platform] for platform in PLATFORMS}
    top_comments = {}
    for platform, rows in by_platform.items():
        liked = sorted((row for row in rows if type(row.get("likes")) is int),
                       key=lambda row: (-row["likes"], row["id"]))[:5]
        top_comments[platform] = [
            {"text": excerpt(row["text"]), "likes": row["likes"], "url": posts[row["post_id"]]["url"],
             "gloss": excerpt(reply.get("glosses", {}).get(row["id"]))} for row in liked]
    regions = Counter(row["region"] for row in comments.values() if row.get("region"))
    coverage = {platform: {**row, "comments": len(by_platform[platform]),
                           "known_creators": len({p["creator"] for p in posts.values()
                                                  if p["platform"] == platform and p.get("creator")})}
                for platform, row in sample["coverage"].items() if platform in by_platform}
    summary = {"subject": excerpt(reply.get("subject")) or "The sample does not establish a common subject.",
               "tone": excerpt(reply.get("tone")) or "No clear tone was identified.",
               "languages": audience.comment_languages(comments.values()),
               "reported_regions": dict(regions), "unknown_region_count": len(comments) - sum(regions.values()),
               "most_liked": top_comments, "coverage": coverage}
    findings = []
    for item in reply.get("findings", []):
        kind, claim = item.get("kind"), excerpt(item.get("claim"))
        if kind not in ("request", "reaction", "attention", "against") or not claim:
            continue
        evidence = _evidence(item.get("evidence", []), posts, comments, requests_only=kind == "request")
        if not evidence:
            continue
        per_post = Counter(ref["post_id"] for ref in evidence if "comment_id" in ref)
        supported_posts = {ref["post_id"] for ref in evidence}
        # Creator identity is platform-local. A cross-platform alias alone cannot prove two people.
        creators = {platform: len({posts[key]["creator"] for key in supported_posts
                                   if posts[key]["platform"] == platform and posts[key].get("creator")})
                    for platform in PLATFORMS}
        recurring = False
        for platform in PLATFORMS:
            platform_posts = [key for key in per_post if posts[key]["platform"] == platform]
            known = {posts[key]["creator"] for key in platform_posts if posts[key].get("creator")}
            if kind != "attention" and len(known) >= 2 and sum(per_post[key] for key in platform_posts) >= 3:
                recurring = True
                break
        findings.append({"kind": kind, "claim": claim, "evidence": evidence, "post_count": len(supported_posts),
                         "known_creators_by_platform": creators, "comments_by_post": dict(per_post),
                         "strength": "recurring" if recurring else "limited"})
    by_question = {part.get("question"): part for part in reply.get("question_parts", [])}
    questions = []
    for question in sample["questions"]:
        part = by_question.get(question, {})
        evidence = _evidence(part.get("evidence", []), posts, comments)
        answer = excerpt(part.get("answer"))
        status = part.get("status")
        if status not in ("answered", "partly") or not evidence or not answer:
            status, answer, evidence = "not_touched", "", []
        questions.append({"question": question, "status": status, "answer": answer, "evidence": evidence})
    return {"sample_id": sample["id"], "summary": summary, "findings": findings,
            "question_parts": questions,
            "test": excerpt(reply.get("test")) if any(row["strength"] == "recurring" for row in findings) else ""}
