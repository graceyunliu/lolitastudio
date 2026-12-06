"""Audience Check links, account setup, budget estimates and evidence rules."""
import json
import os
import re
import tempfile
import unicodedata
from collections import Counter
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from urllib.parse import urlsplit
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


VIDEO_PATH = re.compile(r"/(@[A-Za-z0-9_.]+)/video/([0-9]+)/?")
SHORT_LINK = "This is a short share link. Open the post in your Mac browser and copy the address."
FULL_LINK = "Paste the full TikTok video address from your Mac browser."
BASELINE_PRICE = Decimal("0.005")
FIRST_PULL = 200
CENT = Decimal("0.01")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def apify_limits(token):
    request = Request("https://api.apify.com/v2/users/me/limits", headers={"Authorization": "Bearer " + token})
    try:
        with build_opener(_NoRedirect()).open(request, timeout=12) as response:
            return json.load(response)["data"]
    except HTTPError as e:
        if e.code in (401, 403):
            raise ValueError("Apify did not accept your key for reading account limits.") from None
        raise ValueError("Apify did not return the account limits. Try again.") from None
    except (OSError, URLError, ValueError, KeyError, TypeError):
        raise ValueError("Studio could not read the Apify account limits. Try again.") from None


def save_key(root, token):
    """Verify the key without starting a run, then save it privately."""
    if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{20,256}", token.strip()):
        return {"ok": False, "msg": "Paste an Apify API token."}
    token = token.strip()
    try:
        limits = apify_limits(token)
        limits["limits"]["maxMonthlyUsageUsd"]
        limits["current"]["monthlyUsageUsd"]
        limits["monthlyUsageCycle"]["endAt"]
    except ValueError as e:
        return {"ok": False, "msg": str(e)}
    except (KeyError, TypeError):
        return {"ok": False, "msg": "Apify did not return the account limits. Try again."}
    env_path = os.path.join(root, ".env")
    if os.path.islink(env_path):
        return {"ok": False, "msg": "Studio could not save your Apify key."}
    try:
        try:
            with open(env_path, encoding="utf-8") as existing:
                lines = [line for line in existing if not re.match(r"^\s*(?:export\s+)?APIFY_TOKEN\s*=", line)]
        except FileNotFoundError:
            lines = []
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, prefix=".env.", delete=False) as f:
            tmp = f.name
            try:
                f.writelines(lines)
                if lines and not lines[-1].endswith("\n"):
                    f.write("\n")
                f.write("APIFY_TOKEN=" + token + "\n")
                f.close()
                os.replace(tmp, env_path)
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
    except (OSError, UnicodeError):
        return {"ok": False, "msg": "Studio could not save your Apify key."}
    return {"ok": True, "msg": "Key saved and working."}


def post_url(value):
    """Return the full canonical video URL, with share tracking discarded."""
    try:
        value = value.strip()
        if any(c.isspace() or ord(c) < 32 for c in value):
            raise ValueError(FULL_LINK)
        url = urlsplit(value)
        host = url.netloc.lower()
    except (AttributeError, ValueError):
        raise ValueError(FULL_LINK) from None
    if url.scheme == "https" and (host in ("vm.tiktok.com", "vt.tiktok.com") or
                                    host in ("tiktok.com", "www.tiktok.com") and url.path.startswith("/t/")):
        raise ValueError(SHORT_LINK)
    match = VIDEO_PATH.fullmatch(url.path)
    if url.scheme != "https" or host not in ("tiktok.com", "www.tiktok.com") or not match:
        raise ValueError(FULL_LINK)
    return f"https://www.tiktok.com/{match[1]}/video/{match[2]}"


def idea_source(link, why):
    if isinstance(link, str) and not link.strip():
        return {"post_url": "", "post_why": ""}
    url = post_url(link)
    reason = " ".join(why.split()) if isinstance(why, str) else ""
    if not reason:
        raise ValueError("Add one line on why you want to read this post.")
    if len(reason) > 500:
        raise ValueError("Keep the reason to 500 characters.")
    return {"post_url": url, "post_why": reason}


def estimate(monthly_budget, cycle_charged, provider_limit, provider_used, reset_at, previous=None):
    """Work out the approval amount in cents. The caller supplies verified account limits."""
    amounts = [Decimal(str(v)) for v in (monthly_budget, cycle_charged, provider_limit, provider_used)]
    if any(not v.is_finite() or v < 0 for v in amounts) or not reset_at:
        raise ValueError("Credit information is incomplete.")
    budget, charged, limit, used = amounts
    local_left, provider_left = max(0, budget - charged), max(0, limit - used)
    credit = min(local_left, provider_left).quantize(CENT, rounding=ROUND_FLOOR)
    price = BASELINE_PRICE
    if previous and previous.get("charged_usd") is not None and previous.get("returned", 0) > 0:
        actual = Decimal(str(previous["charged_usd"]))
        if actual.is_finite() and actual > 0:
            price = actual / previous["returned"]
    cap = int(credit / price)
    if previous is None or previous.get("sorted") is True:
        cap = min(FIRST_PULL, cap)
    return {"cap": cap if cap >= FIRST_PULL else 0,
            "approved_usd": (cap * price).quantize(CENT, rounding=ROUND_CEILING) if cap >= FIRST_PULL else Decimal(0),
            "credit_usd": credit, "reset_at": reset_at, "limited_by": "apify" if provider_left < local_left else "studio"}


def prepare_comments(raw):
    """Check the source order first, then retain one anonymous row per known commenter."""
    source = []
    for item in raw:
        if not isinstance(item, dict) or item.get("errorCode") or item.get("repliesToId") or item.get("parentCommentId") or item.get("isReply"):
            continue
        likes = item.get("diggCount")
        source.append((item, likes if type(likes) is int and likes >= 0 else 0))
    counts = [likes for _, likes in source]
    ordered = None
    if len(counts) >= 20:
        rises = sum(b > a for a, b in zip(counts, counts[1:]))
        ordered = 20 * rises <= len(counts) and max(counts) in counts[:10]
    by_author = {}
    repeats = omitted = 0
    for item, likes in source:
        author, text = item.get("uid"), item.get("text")
        if not isinstance(author, (str, int)) or isinstance(author, bool) or not author or not isinstance(text, str) or not text.strip():
            omitted += 1
            continue
        key = str(author)
        old = by_author.get(key)
        if old is not None:
            repeats += 1
        if old is None or likes > old[1]:
            by_author[key] = (re.sub(r"@[\w.]*", "[someone]", text.strip()), likes)
    rows = [{"n": n, "text": text, "likes": likes} for n, (text, likes) in enumerate(by_author.values(), 1)]
    return {"rows": rows, "sorted": ordered, "returned": len(source), "repeats_dropped": repeats, "omitted": omitted}


def comment_language(text):
    """Estimate the main language of a short anonymous comment from script and common words."""
    text = re.sub(r"https?://\S+|\[someone\]", "", unicodedata.normalize("NFC", text.lower()))
    scripts = {name: len(re.findall(pattern, text)) for name, pattern in (
        ("Chinese", r"[\u3400-\u9fff]"), ("Thai", r"[\u0e01-\u0e5b]"),
        ("Japanese", r"[\u3041-\u30ff]"), ("Korean", r"[\uac00-\ud7af]"),
        ("Arabic", r"[\u0600-\u06ff]"), ("Cyrillic text", r"[\u0400-\u04ff]"),
        ("Latin", r"[a-z\u00c0-\u024f\u1e00-\u1eff]"))}
    if not any(scripts.values()):
        return "Other"
    languages = max(scripts, key=scripts.get)
    if scripts["Japanese"]:
        return "Japanese"
    if languages != "Latin":
        return languages
    words = set(re.findall(r"[^\W\d_]+", text))
    if re.search(r"[ăâđêôơưàáảãạèéẻẽẹìíỉĩịòóỏõọùúủũụỳýỷỹỵ\u1ea0-\u1ef9]", text) or words & {
        "khong", "nguoi", "phai", "trong", "nhung", "tui", "vay", "moi", "nhieu", "khum", "trung", "bua", "quan",
    }:
        return "Vietnamese"
    if words & {"yang", "bisa", "boleh", "nggak", "kopinya", "sih", "minum", "bukan", "kalo", "dengan", "sekali",
                "langsung", "bang", "aku", "udah", "kalau", "aja", "gak", "kedai", "tapi", "sama",
                "kopi", "tingkat", "pengumpul", "inilah", "pemurni", "jiwa", "arwah"}:
        return "Indonesian or Malay"
    return "English" if words else "Other"


def comment_languages(rows):
    return dict(Counter(comment_language(row["text"]) for row in rows).most_common())


def top_comments(rows):
    return sorted(rows, key=lambda row: (-row["likes"], row["n"]))[:5]


def question_language(text):
    cues = {"English": r"\benglish\b|英语|英文", "Chinese": r"\bchinese\b|中文|华语",
            "Vietnamese": r"\bvietnamese\b|越南语", "Thai": r"\bthai\b|泰语"}
    return next((name for name, cue in cues.items() if re.search(cue, text, re.I)), None)


def post_fit(idea, question, title):
    """Warn when the preview gives little sign it covers the subject or audience asked about."""
    broad = re.search(r"\b(?:how familiar|how well known|population|market|international|english[- ]speaking)\b|认知度|知名度", question, re.I)
    terms = r"wudang\w*|tai[ -]?chi|taiji|zhang\s+sanfeng|武当|太极|张三丰"
    target = f"{idea.get('title', '')} {idea.get('angle', '')} {question}"
    warnings = []
    if title and re.search(terms, target, re.I) and not re.search(terms, title, re.I):
        warnings.append("The post preview doesn’t mention Wudang, Tai Chi or Zhang Sanfeng. Its comments may not answer your question.")
    elif title:
        words = set(re.findall(r"[a-z]{4,}", (idea.get("title") or "").lower())) - {"video", "about", "with", "from", "this"}
        if words and not words.intersection(re.findall(r"[a-z]{4,}", title.lower())):
            warnings.append("The post’s title doesn’t clearly match your idea. Check the post before spending.")
    else:
        warnings.append("The post preview has no title. Check that the video matches your question before spending.")
    if broad:
        warnings.append("One post gives a hint about its commenters. For a broader audience, try a closer post in the language you’re studying or compare search trends.")
    return warnings


def evidence_themes(themes, comments):
    """Derive evidence from the cleaned comments. Discard unsupported themes."""
    rows = {row["n"]: row for row in comments["rows"]}
    top = set(sorted(rows, key=lambda n: (-rows[n]["likes"], n))[:20])
    candidates = []
    for theme in themes:
        if not isinstance(theme, dict):
            continue
        name, ask = theme.get("name"), theme.get("ask")
        cited, quotes = theme.get("comments"), theme.get("quotes")
        if not all(isinstance(v, str) and v.strip() for v in (name, ask)):
            continue
        if not all(isinstance(v, list) and all(type(n) is int and n in rows for n in v) for v in (cited, quotes)):
            continue
        ids, excerpts = set(cited), list(dict.fromkeys(quotes))
        if len(ids) < 3 or not (ids & top) or not 2 <= len(excerpts) <= 3 or not set(excerpts) <= ids:
            continue
        candidates.append((ids, {"name": name.strip(), "ask": ask.strip(), "commenters": len(ids),
                                 "likes": sum(rows[n]["likes"] for n in ids),
                                 "quotes": [rows[n]["text"] for n in excerpts], "unsure": comments["sorted"] is not True}))
    used, result = set(), []
    for ids, theme in sorted(candidates, key=lambda pair: (-pair[1]["commenters"], -pair[1]["likes"])):
        if not ids & used:
            used.update(ids)
            result.append(theme)
            if len(result) == 3:
                break
    return result
