#!/usr/bin/env python3
"""Rebuild Obsidian X vault folder from /workspace/projects x-notes. Idempotent: wipes and regenerates OUT."""
import re, json, glob, os, shutil, sys
SRC = "/workspace/projects"; OUT = "/workspace/projects/obsidian/export/X"
HEAD = re.compile(r"^###\s+(.*?)\s+\(@([A-Za-z0-9_]+)\)\s+[—-]+\s+(\d{4}-\d{2}-\d{2})\s*$")
ID = re.compile(r"x\.com/[^/\s]+/status/(\d+)")
posts, skipped = {}, []

def parse(path, topic=None, project=None):
    lines = open(path, encoding="utf-8").read().split("\n"); i = 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if not m:
            if lines[i].startswith("### "): skipped.append((path, lines[i], "unparseable heading"))
            i += 1; continue
        name, handle, date = m.groups(); i += 1; meta = {}; quote = []
        while i < len(lines) and not lines[i].startswith("#"):
            l = lines[i]
            mm = re.match(r"^- (\w[\w ]*):\s*(.*)$", l)
            if mm and not quote: meta[mm.group(1).lower()] = mm.group(2).strip()
            elif l.startswith(">"): quote.append(l[1:].lstrip(" ") if l.startswith("> ") else l[1:])
            elif quote and l.strip() and not l.startswith(">"): pass
            i += 1
        url = meta.get("url", ""); idm = ID.search(url)
        if not idm: skipped.append((path, f"{name} (@{handle}) {date}", "no status URL")); continue
        pid = idm.group(1)
        p = posts.setdefault(pid, dict(id=pid, author=name, handle=handle, date=date, url=url,
                                        types=set(), topics=set(), projects=set(), gist="", text=""))
        for t in re.split(r"[+,/ ]+", meta.get("type", "")):
            if t in ("bookmark", "repost"): p["types"].add(t)
        if len(meta.get("gist", "")) > len(p["gist"]): p["gist"] = meta["gist"]
        txt = "\n".join(quote).strip()
        if len(txt) > len(p["text"]): p["text"] = txt
        if topic: p["topics"].add(topic)
        if project: p["projects"].add(project)

for f in sorted(glob.glob(f"{SRC}/x-notes/by-topic/*.md")):
    parse(f, topic=os.path.basename(f)[:-3])
for f in sorted(glob.glob(f"{SRC}/*/x-notes.md")):
    proj = f.split("/")[-2]
    if proj != "x-notes": parse(f, project=proj)

def slug(s, n=6):
    s = re.sub(r"https?://\S+|@\w+", "", s)
    s = re.sub(r'[\\/:*?"<>|#^\[\]\n\r\t]', " ", s)
    w = s.split(); out = " ".join(w[:n]) if len(w) > 1 else s.strip()
    return out[:40].strip(" .") or "post"
def safe(s): return re.sub(r'[\\/:*?"<>|#^\[\]]', "", s).strip(" .") or "unknown"
def tt(t): return t.replace("&", "and").replace(" ", "-")
def yq(s): return json.dumps(s, ensure_ascii=False)


# ---- Worldview hierarchy (Kong): 1 Christ (the Whole) > 2 Politics and History > 3 Me and Others ----
TIER_NAMES = {1: "1 Christ (the Whole)", 2: "2 Politics and History", 3: "3 Me and Others"}
TOPIC_TIER = {"faith-and-religion": 1, "us-politics": 2, "texas-senate-race": 2, "china-and-world": 2, "fraud-and-scams": 2}
PROJECT_TIER = {"charlie-kirk-debates": 2, "trump-posts-analysis": 2, "fraud-investigation": 2, "virginia-virtual-heritage": 2}
KW = lambda *w: re.compile(r"\b(" + "|".join(w).replace("~", "\\w*") + r")\b", re.I)
EXCL = re.compile(r"\b(holy|oh my god|my god|omg|good lord|god ?damn|for god'?s sake)\b[\s,!.]*(f|sh|crap|cow|moly|smokes)?\S*", re.I)
K_FAITH = KW("christ", "jesus", "god", "gospel", "bible", "scripture", "church", "faith", "pray(er|ing)?", "holy", "lord", "christian(s|ity)?", "salvation", "sin", "heaven", "theolog~", "catholic", "orthodox", "psalm~", "spiritual~", "relig~", "devotion~", "miracle~", "bishop~", "archbishop~", "pastor~", "worship~")
K_FAITH_CJK = re.compile("上帝|基督|耶稣|圣经|祷告|教会|信仰")
K_POL = KW("trump", "biden", "harris", "democrat~", "republican~", "gop", "senate", "congress", "election~", "vote~", "president~", "government", "ccp", "communis~", "socialis~", "marxis~", "ideolog~", "politic~", "history", "historical", "war", "empire", "regime", "dictator~", "constitution", "fraud", "corruption", "policy")
K_POL_CJK = re.compile("中共|共产党|习近平|政治|选举|政府")
K_NATURE = KW("nature", "natural", "creation", "universe", "earth", "cosmos", "science", "physics", "biology", "evolution", "climate", "animal~", "energy")
K_TECH = KW("ai", "robot~", "gpu~", "bitcoin", "btc", "tech~", "engineer~", "build~", "tool~", "model~", "agent~", "hardware", "software", "code")
K_FAMILY = KW("family", "families", "father~", "mother~", "dad", "mom", "parent~", "child~", "kid~", "son", "daughter", "wife", "husband", "marriage", "married", "baby", "elder~", "grandparent~")
K_WORK = KW("work~", "business~", "job~", "startup~", "company", "companies", "career", "money", "invest~", "market~", "sales?", "customer~", "hvac", "ecommerce", "revenue", "founder~", "entrepreneur~", "product~")
K_SEX = KW("sex", "sexual~", "porn~", "dating", "erotic~")
WORK_TOPICS = {"ai-video-and-creative", "bitcoin", "ecommerce-and-business-ideas", "grok-bot-and-agents", "robotics-and-hardware"}
WORK_PROJECTS = {"ai-adoption", "bitcoin", "data-brokerage", "ecommerce", "gpu-hosting", "hvac-marketing", "robotics", "spiral-ai-videos", "therapy-book", "anime", "elder-scam"}
REL_ORDER = ["God-with-nature", "nature-with-man", "man-with-man", "man-with-God"]
DOM_ORDER = ["spirituality", "work", "family", "sexuality"]
ambiguous = []
# Kong-approved overrides: posts about Christians / Christian persecution filed under political topics -> tier 1
CHRISTIAN_OVERRIDE = {
    "2113644719376838673",  # howertonjosh: ~8M Texas Christians projected not to vote
    "2114499835864986077",  # Rebecca68467509: interview with Chinese Christian volunteers canvassing in Texas
}
def classify(p):
    blob = EXCL.sub(" ", " ".join([p["gist"], p["text"]]))
    tiers = {TOPIC_TIER[t] for t in p["topics"] if t in TOPIC_TIER} | {PROJECT_TIER[x] for x in p["projects"] if x in PROJECT_TIER}
    why = "topic/project"
    faith, pol = bool(K_FAITH.search(blob) or K_FAITH_CJK.search(blob)), bool(K_POL.search(blob) or K_POL_CJK.search(blob))
    if not tiers:
        why = "keyword"
        if faith: tiers.add(1)
        elif pol: tiers.add(2)
        else: tiers.add(3); why = "default"
    tier = min(tiers)
    if tier == 1 and not faith:  # filed under faith-and-religion but recorded text has no faith signal
        tier = 2 if (pol or 2 in tiers) else 3; ambiguous.append((p, f"faith-and-religion topic but no faith words in text; placed tier {tier}"))
    if p["id"] in CHRISTIAN_OVERRIDE and tier > 1:
        tier = 1; why = "override: Christians/persecution (Kong approved)"
    rel, dom = set(), set()
    if p["id"] in CHRISTIAN_OVERRIDE: rel |= {"man-with-God", "man-with-man"}; dom.add("spirituality")
    if tier == 1 or faith: rel.add("man-with-God"); dom.add("spirituality")
    if (tier == 1 or faith) and K_NATURE.search(blob): rel.add("God-with-nature")
    if K_NATURE.search(blob) or K_TECH.search(blob) or p["topics"] & {"robotics-and-hardware", "bitcoin"}: rel.add("nature-with-man")
    if tier == 2 or pol or K_FAMILY.search(blob) or p["topics"] & (WORK_TOPICS | {"fraud-and-scams", "misc"}): rel.add("man-with-man")
    if not rel: rel.add("man-with-man")
    if p["topics"] & WORK_TOPICS or p["projects"] & WORK_PROJECTS or K_WORK.search(blob): dom.add("work")
    if K_FAMILY.search(blob): dom.add("family")
    if K_SEX.search(blob): dom.add("sexuality")
    if faith and tier > 1 and p["id"] not in CHRISTIAN_OVERRIDE: ambiguous.append((p, f"faith keywords but tier {tier} from {why}"))
    if pol and tier == 3: ambiguous.append((p, "political keywords but tier 3"))
    if why == "default" and not p["text"] and not p["gist"]: ambiguous.append((p, "no text/gist; defaulted to tier 3"))
    p.update(tier=tier, rel=[r for r in REL_ORDER if r in rel], dom=[d for d in DOM_ORDER if d in dom], why=why)
for p in posts.values(): classify(p)

PRESERVE = ["X Mind Map.md"]  # not generated here; keep untouched across rebuilds
kept = {f: open(f"{OUT}/{f}", "rb").read() for f in PRESERVE if os.path.exists(f"{OUT}/{f}")}
if os.path.isdir(OUT): shutil.rmtree(OUT)
for d in ("Posts", "Topics", "Projects", "Hierarchy", "Relationships", "Domains", "Layers", "Assets"): os.makedirs(f"{OUT}/{d}")
names, used = {}, set()
for p in sorted(posts.values(), key=lambda p: (p["date"], p["id"])):
    base = safe(f"{p['date']} {p['handle']} {slug(p['gist'] or p['text'])}")
    n = base if base.lower() not in used else f"{base} {p['id'][-6:]}"
    used.add(n.lower()); names[p["id"]] = n
    typ = "bookmark" if "bookmark" in p["types"] else ("repost" if p["types"] else "unknown")
    tags = ["x"] + [f"x/{t}" for t in sorted(p["types"])] + [f"topic/{tt(t)}" for t in sorted(p["topics"])] + [f"project/{tt(x)}" for x in sorted(p["projects"])] + [f"tier/{p['tier']}"] + [f"relationship/{r}" for r in p["rel"]] + [f"domain/{d}" for d in p["dom"]]
    fm = ["---", f"author: {yq(p['author'])}", f"handle: {yq('@'+p['handle'])}", f"date: {p['date']}",
          f"url: {p['url']}", f"tier: {p['tier']}", f"tier_name: {yq(TIER_NAMES[p['tier']])}", f"relationships: [{', '.join(p['rel'])}]", f"domains: [{', '.join(p['dom'])}]", f"id: {yq(p['id'])}", f"type: {typ}", f"types: [{', '.join(sorted(p['types']))}]",
          "topics:" if p["topics"] else "topics: []"] + [f"  - {yq('[['+t+']]')}" for t in sorted(p["topics"])] + ["projects:" if p["projects"] else "projects: []"] + \
         [f"  - {yq('[['+x+']]')}" for x in sorted(p["projects"])] + ["tags:"] + [f"  - {t}" for t in tags] + ["---", ""]
    body = [f"# {p['author']} (@{p['handle']}) — {p['date']}", ""]
    if p["gist"]: body += [f"**Gist:** {p['gist']}", ""]
    if p["text"]: body += ["\n".join("> " + l if l else ">" for l in p["text"].split("\n")), ""]
    body += [f"[Open on X]({p['url']})", ""]
    links = [f"[[{t}]]" for t in sorted(p["topics"])] + [f"[[{x}]]" for x in sorted(p["projects"])]
    if links: body += ["Related: " + " · ".join(links), ""]
    body += [f"Up: [[{TIER_NAMES[p['tier']]}]] · " + " · ".join(f"[[{r}]]" for r in p["rel"]) + ("".join(f" · [[{d}]]" for d in p["dom"])), ""]
    open(f"{OUT}/Posts/{n}.md", "w", encoding="utf-8").write("\n".join(fm + body))

def hub(kind, key):
    ps = sorted([p for p in posts.values() if key in p[kind]], key=lambda p: p["date"], reverse=True)
    up = TIER_NAMES[TOPIC_TIER.get(key, 3)] if kind == "topics" else TIER_NAMES[PROJECT_TIER.get(key, 3)]
    lines = ["---", f"type: {kind[:-1]}-hub", "tags:", f"  - x/{kind[:-1]}", "---", "", f"Up: [[{up}]]", "", f"# {key}", "",
             f"{len(ps)} X posts.", ""]
    lines += [f"- {p['date']} [[{names[p['id']]}|@{p['handle']}: {(p['gist'] or p['text'])[:80].replace(chr(10),' ').replace('|','/').replace(']','')}]]" for p in ps]
    return ps, "\n".join(lines) + "\n"
topics = sorted({t for p in posts.values() for t in p["topics"]})
projects = sorted({x for p in posts.values() for x in p["projects"]})
tc, pc = {}, {}
for t in topics:
    ps, s = hub("topics", t); tc[t] = len(ps); open(f"{OUT}/Topics/{t}.md", "w", encoding="utf-8").write(s)
for x in projects:
    ps, s = hub("projects", x); pc[x] = len(ps); open(f"{OUT}/Projects/{x}.md", "w", encoding="utf-8").write(s)


def plink(p): return f"- {p['date']} [[{names[p['id']]}|@{p['handle']}: {(p['gist'] or p['text'])[:80].replace(chr(10),' ').replace('|','/').replace(']','')}]]"
def tier_of_topic(t): return TOPIC_TIER.get(t, 3)
tierc = {k: sum(1 for p in posts.values() if p["tier"] == k) for k in (1, 2, 3)}
relc = {r: sum(1 for p in posts.values() if r in p["rel"]) for r in REL_ORDER}
domc = {d: sum(1 for p in posts.values() if d in p["dom"]) for d in DOM_ORDER}
TIER_DESC = {1: "Christ as the whole: faith, God, Scripture, creation, meaning. The highest order; everything below sits inside it.",
             2: "Politics and the history of politics: US politics, Texas races, China and the world, history parallels, ideology, fraud by states and governments.",
             3: "Me in my relationship with others: work, family, business, tech, AI, Bitcoin, creative work, everyday life."}
for k in (1, 2, 3):
    ps = sorted([p for p in posts.values() if p["tier"] == k], key=lambda p: p["date"], reverse=True)
    L = ["---", "type: tier-hub", f"tier: {k}", "tags:", "  - x/tier", "---", ""]
    L += [f"Up: [[{TIER_NAMES[k-1]}]]", ""] if k > 1 else ["Up: [[X Index]]", ""]
    L += [f"# {TIER_NAMES[k]}", "", TIER_DESC[k], "", f"{len(ps)} X posts at this tier.", ""]
    if k < 3: L += [f"Next tier down: [[{TIER_NAMES[k+1]}]]", ""]
    L += ["## Topics", ""] + [f"- [[{t}]] ({tc[t]})" for t in topics if tier_of_topic(t) == k]
    pr = [x for x in projects if PROJECT_TIER.get(x, 3) == k]
    if pr: L += ["", "## Projects", ""] + [f"- [[{x}]] ({pc[x]})" for x in pr]
    L += ["", "## Posts", ""] + [plink(p) for p in ps]
    open(f"{OUT}/Hierarchy/{TIER_NAMES[k]}.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
REL_DESC = {"God-with-nature": "God's relationship with creation and the natural order.", "nature-with-man": "Man with the natural and material world: science, technology, tools, energy, money as hard reality.",
            "man-with-man": "People with each other: politics, society, business, family, community.", "man-with-God": "Man's relationship with God: faith, prayer, Scripture, meaning."}
for r in REL_ORDER:
    ps = sorted([p for p in posts.values() if r in p["rel"]], key=lambda p: p["date"], reverse=True)
    L = ["---", "type: relationship-hub", "tags:", "  - x/relationship", "---", "", f"Up: [[{TIER_NAMES[1]}]]", "", f"# {r}", "", REL_DESC[r], "", f"{len(ps)} X posts.", ""]
    for k in (1, 2, 3):
        sub = [p for p in ps if p["tier"] == k]
        if sub: L += [f"## [[{TIER_NAMES[k]}]] ({len(sub)})", ""] + [plink(p) for p in sub] + [""]
    L[L.index(f"{len(ps)} X posts.") + 2:L.index(f"{len(ps)} X posts.") + 2] = ["## Delve in: domains", ""] + [f"- [[{r} - {d}]] ({sum(1 for p in ps if d in p['dom'])})" for d in ["work", "family", "spirituality", "sexuality"] if any(d in p["dom"] for p in ps)] + [""]
    open(f"{OUT}/Relationships/{r}.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
for d in DOM_ORDER:
    ps = sorted([p for p in posts.values() if d in p["dom"]], key=lambda p: p["date"], reverse=True)
    L = ["---", "type: domain-hub", "tags:", "  - x/domain", "---", "", f"Up: [[{TIER_NAMES[1] if d == 'spirituality' else TIER_NAMES[3]}]]", "", f"# {d}", ""]
    if d == "sexuality": L += ["Tagged only where a post is clearly about it. Kept minimal on purpose.", ""]
    L += [f"{len(ps)} X posts.", ""] + [plink(p) for p in ps]
    open(f"{OUT}/Domains/{d}.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

idx = ["# X Index", "", f"{len(posts)} unique posts (deduplicated by status id). Regenerate with `python3 /workspace/projects/obsidian/export/build.py`.", "",
       "## Hierarchy (highest first)", ""] + [f"{k}. [[{TIER_NAMES[k]}]] ({tierc[k]}) — " + ", ".join(f"[[{t}]]" for t in topics if tier_of_topic(t) == k) for k in (1, 2, 3)] + \
      ["", "## Four relationships", ""] + [f"- [[{r}]] ({relc[r]})" for r in REL_ORDER] + \
      ["", "## Life domains", ""] + [f"- [[{d}]] ({domc[d]})" for d in DOM_ORDER if d != "sexuality"] + \
      ["", "## Topics", ""] + [f"- [[{t}]] ({tc[t]})" for t in sorted(topics, key=lambda t: -tc[t])] + \
      ["", "## Projects", ""] + [f"- [[{x}]] ({pc[x]})" for x in sorted(projects, key=lambda x: -pc[x])] + \
      ["", "## Latest 20", ""] + [f"- [[{names[p['id']]}]]" for p in sorted(posts.values(), key=lambda p: (p["date"], p["id"]), reverse=True)[:20]]
open(f"{OUT}/X Index.md", "w", encoding="utf-8").write("\n".join(idx) + "\n")

# JSON Canvas: top-down tree. Christ top, tier 2, tier 3; topic hubs under their tier; projects under topics row; relationships/domains at side.
nodes, edges = [], []
TY = {1: 0, 2: 700, 3: 1400}
for k in (1, 2, 3):
    nodes.append(dict(id=f"tier-{k}", type="file", file=f"X/Hierarchy/{TIER_NAMES[k]}.md", x=-250, y=TY[k], width=500, height=240, color="6" if k == 1 else ("1" if k == 2 else "3")))
    if k > 1: edges.append(dict(id=f"e-tier-{k-1}-{k}", fromNode=f"tier-{k-1}", fromSide="bottom", toNode=f"tier-{k}", toSide="top", label=f"{tierc[k]} posts"))
for k in (1, 2, 3):
    ts = [t for t in topics if tier_of_topic(t) == k]
    w = 320; x0 = -(len(ts) * w) // 2
    for j, t in enumerate(ts):
        nodes.append(dict(id=f"t-{t}", type="file", file=f"X/Topics/{t}.md", x=x0 + j * w, y=TY[k] + 320, width=300, height=180, color="4"))
        edges.append(dict(id=f"e-tier{k}-{t}", fromNode=f"tier-{k}", fromSide="bottom", toNode=f"t-{t}", toSide="top", label=str(tc[t])))
pw = 270; px0 = -(len(projects) * pw) // 2
for j, x in enumerate(projects):
    nodes.append(dict(id=f"p-{x}", type="file", file=f"X/Projects/{x}.md", x=px0 + j * pw, y=2300, width=250, height=140, color="5"))
for t in topics:
    for x in projects:
        n = sum(1 for p in posts.values() if t in p["topics"] and x in p["projects"])
        if n: edges.append(dict(id=f"e-{t}-{x}", fromNode=f"t-{t}", fromSide="bottom", toNode=f"p-{x}", toSide="top", label=str(n)))
side = [("r", r, f"X/Relationships/{r}.md", relc[r]) for r in REL_ORDER] + [("d", d, f"X/Domains/{d}.md", domc[d]) for d in DOM_ORDER if d != "sexuality"]
for j, (kind, key, f, c) in enumerate(side):
    nodes.append(dict(id=f"{kind}-{key}", type="file", file=f, x=2200 if kind == "r" else 2600, y=(j if kind == "r" else j - 4) * 300, width=320, height=200, color="2"))
for r in REL_ORDER:
    for k in (1, 2, 3):
        n = sum(1 for p in posts.values() if r in p["rel"] and p["tier"] == k)
        if n: edges.append(dict(id=f"e-{r}-{k}", fromNode=f"tier-{k}", fromSide="right", toNode=f"r-{r}", toSide="left", label=str(n)))
json.dump(dict(nodes=nodes, edges=edges), open(f"{OUT}/X.canvas", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

LAYER_DOMS = ["work", "family", "spirituality", "sexuality"]
# ===== Water Map: layer 0 Christ (water) > layer 1 four relationships > layer 2 domains =====
combos = {}
for r in REL_ORDER:
    for d in LAYER_DOMS:
        ps = sorted([p for p in posts.values() if r in p["rel"] and d in p["dom"]], key=lambda p: p["date"], reverse=True)
        if not ps: continue
        combos[(r, d)] = len(ps)
        L = ["---", "type: layer-hub", "layer: 2", f"relationship: {r}", f"domain: {d}", "tags:", "  - x/layer", "---", "",
             f"Up: [[{r}]] · [[{TIER_NAMES[1]}]]", "", f"# {r} - {d}", "", f"{len(ps)} X posts in {r} × {d}.", ""] + [plink(p) for p in ps]
        open(f"{OUT}/Layers/{r} - {d}.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
nodom = sum(1 for p in posts.values() if not p["dom"])
open(f"{OUT}/Assets/christ-water.svg", "w", encoding="utf-8").write("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800" width="800" height="800">
<defs><radialGradient id="w" cx="45%" cy="40%" r="60%"><stop offset="0" stop-color="#bfe9ff"/><stop offset="0.45" stop-color="#3a9ad9"/><stop offset="1" stop-color="#0b3a6e"/></radialGradient>
<radialGradient id="g" cx="40%" cy="30%" r="35%"><stop offset="0" stop-color="#fff" stop-opacity="0.55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>
<circle cx="400" cy="400" r="390" fill="url(#w)"/>
""" + "".join(f'<ellipse cx="400" cy="420" rx="{r}" ry="{int(r*0.42)}" fill="none" stroke="#e6f7ff" stroke-opacity="{0.55-0.08*i:.2f}" stroke-width="{4-0.5*i}"/>\n' for i, r in enumerate((60, 120, 185, 250, 315))) + """<circle cx="400" cy="400" r="390" fill="url(#g)"/>
<circle cx="400" cy="400" r="388" fill="none" stroke="#082a52" stroke-width="6"/>
<text x="400" y="395" text-anchor="middle" font-family="Georgia, serif" font-size="64" fill="#ffffff" stroke="#0b3a6e" stroke-width="1.5">Christ</text>
<text x="400" y="460" text-anchor="middle" font-family="Georgia, serif" font-size="40" font-style="italic" fill="#eaf8ff">(the Whole)</text>
</svg>
""")
REL_COLOR = {"God-with-nature": "#2e8b57", "nature-with-man": "#c8862a", "man-with-man": "#c0392b", "man-with-God": "#7d3cbf"}
DOM_COLOR = {"work": "4", "family": "3", "spirituality": "6", "sexuality": None}
WN, WE = [], []
WN.append(dict(id="g-water", type="group", label="Layer 0 · Christ (the Whole)", x=-1900, y=-1500, width=3800, height=3400, color="#1f6fb2"))
WN.append(dict(id="water", type="file", file="X/Assets/christ-water.svg", x=-400, y=-1380, width=800, height=800))
WN.append(dict(id="christ-hub", type="file", file=f"X/Hierarchy/{TIER_NAMES[1]}.md", x=-260, y=-560, width=520, height=200, color="#1f6fb2"))
WN.append(dict(id="water-text", type="text", text=f"# Christ (the Whole)\n\nThe body of water everything sits in. Delve in → four relationships → domains.\n\n[[{TIER_NAMES[1]}]] · {len(posts)} posts", x=460, y=-1300, width=420, height=260, color="#1f6fb2"))
WE.append(dict(id="e-water-hub", fromNode="water", fromSide="bottom", toNode="christ-hub", toSide="top"))
GW = 880; gx0 = -2 * GW + 20
for i, r in enumerate(REL_ORDER):
    gx = gx0 + i * (GW + 30); ds = [d for d in LAYER_DOMS if (r, d) in combos]
    WN.append(dict(id=f"g-{r}", type="group", label=f"Layer 1 · {r} ({relc[r]})", x=gx, y=-260, width=GW - 40, height=2060, color=REL_COLOR[r]))
    WN.append(dict(id=f"r-{r}", type="file", file=f"X/Relationships/{r}.md", x=gx + 40, y=-200, width=GW - 120, height=320, color=REL_COLOR[r]))
    WN.append(dict(id=f"rc-{r}", type="text", text=f"**{r}** · {relc[r]} posts", x=gx + 40, y=140, width=GW - 120, height=70, color=REL_COLOR[r]))
    WE.append(dict(id=f"e-hub-{r}", fromNode="christ-hub", fromSide="bottom", toNode=f"r-{r}", toSide="top", label=str(relc[r]), color=REL_COLOR[r]))
    WN.append(dict(id=f"g2-{r}", type="group", label="Layer 2 · domains", x=gx + 20, y=260, width=GW - 80, height=1500, color=REL_COLOR[r]))
    y = 310
    for d in ds:
        small = d == "sexuality"; h = 140 if small else 300
        n = dict(id=f"c-{r}-{d}", type="file", file=f"X/Layers/{r} - {d}.md", x=gx + 60 + (120 if small else 0), y=y, width=GW - 160 - (240 if small else 0), height=h)
        if DOM_COLOR[d]: n["color"] = DOM_COLOR[d]
        WN.append(n); WE.append(dict(id=f"e-{r}-{d}", fromNode=f"r-{r}", fromSide="bottom", toNode=f"c-{r}-{d}", toSide="top", label=str(combos[(r, d)])))
        y += h + 40
json.dump(dict(nodes=WN, edges=WE), open(f"{OUT}/X Water Map.canvas", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
M = ["---", "markmap:", "  initialExpandLevel: 3", "---", "", f"# [[{TIER_NAMES[1]}|Christ (the Whole)]] ({len(posts)})", ""]
for r in REL_ORDER:
    M += [f"## [[{r}]] ({relc[r]})", ""]
    for d in LAYER_DOMS:
        if (r, d) not in combos: continue
        M += [f"### [[{r} - {d}|{d}]] ({combos[(r, d)]})", ""]
        M += [f"- [[{names[p['id']]}|{p['date']} @{p['handle']}]]" for p in sorted([p for p in posts.values() if r in p["rel"] and d in p["dom"]], key=lambda p: p["date"], reverse=True)] + [""]
open(f"{OUT}/X Water Map.md", "w", encoding="utf-8").write("\n".join(M) + "\n")
for f, b in kept.items(): open(f"{OUT}/{f}", "wb").write(b)
json.dump([dict(id=p["id"], note=names[p["id"]], tier=p["tier"], reason=r) for p, r in ambiguous], open(f"{OUT}/../ambiguous.json", "w"), ensure_ascii=False, indent=1)
json.dump([dict(file=a, item=b, reason=c) for a, b, c in skipped], open(f"{OUT}/../skipped.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(dict(combos={f"{r} - {d}": n for (r, d), n in combos.items()}, nodomain=nodom, posts=len(posts), tiers=tierc, relationships=relc, domains=domc, ambiguous=len(ambiguous), topics=tc, projects=pc, skipped=len(skipped),
      untopiced=sum(1 for p in posts.values() if not p["topics"]), noproject=sum(1 for p in posts.values() if not p["projects"])), ensure_ascii=False))
