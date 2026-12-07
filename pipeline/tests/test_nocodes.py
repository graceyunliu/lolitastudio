"""noCodes (bin/ui.html) keeps lesson codes and file paths out of on-screen sentences.
Every case here came from an independent check on Dec 6, 2026 (rule: every correction becomes a check)."""
import json, os, re, shutil, subprocess, sys

HTML = os.path.join(os.path.dirname(__file__), "..", "bin", "ui.html")
CASES = [
    ("inside it (L029).", "inside it."),
    ("start (L062 CHAIN)", "start"),
    ("a （L029） b", "a b"),
    ("since L029 says", "since a rule says"),
    ("L025's Wan3/Kling routing rule", "the Wan3/Kling routing rule"),
    ("para\n\n(L029) next", "para\n\nnext"),
    ("see [L029](kb/x.md) ok", "see ok"),
    ("(S01, L011)", "(S01)"),
    ("bare L062 CHAIN here", "bare here"),
    ("per L011 AND L025", "per these rules"),
    ("and L014 costume words", "and costume words"),
    ("check L011 first", "check a rule first"),
    ("the L062 rule", "the rule"),
    ("Done. L029 says no music.", "Done. A rule says no music."),
    ("(five sources; L071 no slow motion asked of the model, L073 named moves", "(five sources; no slow motion asked of the model, named moves"),
    ("Log it in release/post-log.md now", "Log it in the post log now"),
    ("see structure/paths-map-B2.png", "see the paths map B2"),
    ("use masters/swordswoman-face.png", "use the swordswoman face"),
    ("edit shots.yaml", "edit the shots"),
    ("https://example.com/docs/readme.md", "https://example.com/docs/readme.md"),
    ("A LED light (fine)", "A LED light (fine)"),
    ("L013 and L014 costume words", "costume words"),
    ("按 L011 拍近景", "按规则拍近景"),
    ("- item\n    - nested\n\n    code  block", "- item\n    - nested\n\n    code  block"),
    ("call fn() now", "call fn() now"),
    ("[the brief](kb/craft/brief.md)", "[the brief](kb/craft/brief.md)"),
    ("empty () stays", "empty () stays"),
    ("x (L029) y\n  - indented (L011) line", "x y\n  - indented line"),
]


def main():
    node = shutil.which("node")
    if not node:
        print("SKIP test_nocodes: node not installed")
        return 0
    src = open(HTML, encoding="utf-8").read()
    m = re.search(r"^function noCodes\(t\)\{.*?\n(?=function )", src, re.S | re.M)
    assert m, "noCodes not found in ui.html"
    js = m.group(0) + "\nconst C=" + json.dumps(CASES, ensure_ascii=False) + ";\nlet bad=0;for(const [i,o] of C){const r=noCodes(i);if(r!==o){bad++;console.log('FAIL',JSON.stringify(i),'->',JSON.stringify(r),'want',JSON.stringify(o))}}\nconsole.log(bad?bad+' failed':'ok '+C.length);process.exit(bad?1:0)\n"
    r = subprocess.run([node, "-e", js], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
