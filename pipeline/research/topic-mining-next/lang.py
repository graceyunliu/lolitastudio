"""Rough language check for one YouTube comment. No model, no network.

Returns a code, or None when the comment is too short or unclear to tell. Unclear comments are not counted either way.
"""
import re

SCRIPTS = [("ko", "\uac00-\ud7a3"), ("ja", "\u3040-\u30ff"), ("zh", "\u4e00-\u9fff"), ("ru", "\u0400-\u04ff"),
           ("ar", "\u0600-\u06ff"), ("hi", "\u0900-\u097f"), ("th", "\u0e00-\u0e7f"), ("bn", "\u0980-\u09ff"),
           ("ta", "\u0b80-\u0bff")]
SCRIPT_RE = [(c, re.compile(f"[{r}]")) for c, r in SCRIPTS]
STOP = {
    "en": "the is was are this that and you your she her he him his they them it's i'm so to of for in with my we not but what how "
          "just can't don't have has it be love when who please next episode story wait these would should "
          "beautiful amazing very good nice loved enjoyed can did didn't do movie ending absolutely truly finally really never "
          "more no yes about at from if there their our been being were had than too still only because",
    "es": "el los las una que por para con está esta muy pero como más qué su sus es y del al historia hermosa gracias quiero capítulo cuando",
    "pt": "o os uma que não muito com por para mais isso você ela ele é e do da história linda obrigada quero mas são",
    "fr": "le les une est et que pas pour dans avec très je vous elle mais c'est j'ai merci histoire",
    "de": "der die das und ist nicht ich ein eine sehr mit für auf aber schön",
    "it": "il che non è una per con sono molto bella di gli storia grazie",
    "id": "yang dan ini itu tidak ada aku kamu banget sangat dengan untuk dia mereka juga bagus ceritanya saya kapan lanjut ya nya ampun bgt cakep suka lagi sampai selalu gak nonton malam",
    "tl": "ang ng sa na ako ikaw siya hindi mga ko po ito naman lang yung kasi ganda",
    "hinglish": "hai ka ki ke ko nahi bhi kya mein yeh ye wo aur tha kar raha bahut yaar mujhe vo wala vala ladki ladka hain hum bhai kyu kyo jab bas",
    "tr": "bir ve bu çok için ama ne değil güzel dizi",
    "cs": "je se že jsem děkuji moc příběh krásný velmi ale tento těším som ďakujem veľmi",
    "pl": "się jest nie że bardzo film piękny dziękuję cudowny jak czy na z najpiękniejszy",
    "ro": "și este sa va nu film foarte frumos frumoasa mulțumesc dar mai din cu poveste",
    "vi": "là và của không có một rất phim này cho",
}
STOP = {k: set(v.split()) for k, v in STOP.items()}
# Everyday English words that are never fan vocabulary on their own. Used by mine.recurring().
COMMON = STOP["en"] | set(
    "i me all one two much many as an up or by on us am also such other others some any each every both most few lot bit now then after "
    "before again once first last second time times year years day over out into off down away back around through until till while since "
    "between without like liked want wanted need needed needs know knew known think thought say said saying tell told see seen saw look "
    "looks looked looking watch watched watching find found make makes made making give gave given gives take took get gets got getting "
    "go going goes gone went come came coming keep keeps kept let put use used try tried start started stop leave left show work works "
    "thing things something anything everything nothing someone anyone everyone people person guys man men woman women girl girls boy he's "
    "she's i've i'll i'd you're we're they're isn't doesn't didn't didnt dont wasn't couldn't haven't won't ain't there's that's what's its im "
    "part full whole half end start point place way side own same different another new old long short little big right wrong real true "
    "thank thanks please sorry oh omg wow lol god hope wish feel feels feeling mean understand remember forget actually definitely "
    "honestly especially maybe probably already always ever yet even else almost enough far here there where which who whose why will "
    "could might must does doing done being great wonderful excellent awesome perfect lovely fantastic incredible brilliant cool cute best "
    "better bad worth job drama dramas movie movies film films series video videos story stories storyline episode episodes scene scenes "
    "character characters book books read reading version ai music song words name title comment sharing kind sort gonna kinda us me".split())
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")


def lang(text):
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 4:
        return None
    counts = {code: len(rx.findall(text)) for code, rx in SCRIPT_RE}
    if counts["ja"]:
        counts["ja"] += counts.pop("zh")
    code = max(counts, key=counts.get)
    if counts[code] >= 0.4 * len(letters):
        return code
    words = [w.lower().replace("’", "'") for w in WORD.findall(text)]
    score = {k: sum(w in s for w in words) for k, s in STOP.items()}
    best = max(score, key=score.get)
    if score[best] == 0 or sorted(score.values())[-2] == score[best]:
        return None
    return best
