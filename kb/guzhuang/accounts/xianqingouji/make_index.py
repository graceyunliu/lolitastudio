import csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
G = [
 ("嫁金钗 (direct references for Grace's production)", [17,14,16,12]),
 ("Drama wardrobes", [11,13,15,9,7,56]),
 ("Time-travel choice sheets (手稿)", [10,4,5,6,3,8]),
 ("Era looks", [32,20,30,24,36,18,48,49,51,52,25,23]),
 ("Character types", [35,33,29,27,28]),
 ("Face: eyes, brows, makeup, 花钿", [44,39,21,38,31,67,66]),
 ("Hair and headwear", [1,37,2,47,41,50,42,34,75,61,59,65]),
 ("Garment structure", [77,45,43,22,76,55]),
 ("Accessories: waist, neck, ears", [78,72,6,60,62,73,26,64,58]),
 ("Shawls, capes, 披帛", [68,69,74,63,46,8]),
 ("Color and pattern", [53,54,57,71,70,79,80]),
 ("Lifestyle and themes", [40,19]),
]
CARD={6:'yaoshi',3:'fuyan',1:'touguan',5:'binv',21:'meixing'}
CARD={k:f"20261111_xianqingouji_{v}.md" for k,v in CARD.items()}
for f in os.listdir(os.path.join(HERE,"..","..","cards")):
    m=re.match(r"20261111_xianqingouji_((?:\d+_)+)",f)
    if m:
        for n in m.group(1).strip("_").split("_"): CARD[int(n)]=f
rows = {int(r[0]): r for r in csv.reader(open(os.path.join(HERE,"posts.tsv"),encoding="utf-8"), delimiter="\t")}
seen=set(); out=["# 闲情偶寄 · all posts (captured 2026-11-11)","","80 posts, 697 slides, all carded in `../../cards/`. The images were deleted after carding; rerun `python3 download.py` to fetch them again (image ids are in `posts.tsv`).","","Save% = saves ÷ likes. Above ~70% means people keep it as reference.",""]
for name, ns in G:
    out += [f"## {name}","","| # | Date | Post | Slides | Likes | Saves | Save% | Comments | Card |","|---|---|---|---|---|---|---|---|---|"]
    for n in ns:
        r=rows[n]; seen.add(n)
        L=int(r[3] or 0); S=int(r[4] or 0); pct=f"{round(100*S/L)}%" if L else ""
        title=r[7].replace("|","/"); cap=r[8].replace("|","/")
        t = title + (f"<br>*{cap}*" if cap and cap!=r[7] else "")
        out.append(f"| {n} | {r[2]} | [{t}](https://www.xiaohongshu.com/explore/{r[1]}) | {len(r[10].split())} | {L:,} | {S:,} | {pct} | {r[5] or 0} | [card](../../cards/{CARD.get(n,'')}) |")
    out.append("")
miss=[n for n in rows if n not in seen]
if miss: out += ["## Uncategorized",""]+[f"- {n} {rows[n][7]}" for n in miss]
open(os.path.join(HERE,"INDEX.md"),"w",encoding="utf-8").write("\n".join(out)+"\n")
print("missing:",miss)
