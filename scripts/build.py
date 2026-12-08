"""Regenerate data/checklist.json, checklists/*.md and docs/index.html from GUIDE.md.

Usage: python3 scripts/build.py   (no dependencies beyond Python 3.8+)
Edit GUIDE.md (item tables keep the form | ID | Item | What to check | ... |), then run this script."""
import json, re, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "GUIDE.md")
OUT = sys.argv[2] if len(sys.argv) > 2 else ROOT
text = open(SRC, encoding="utf-8").read()
lines = text.splitlines()

PART_ORDER = ["A", "B", "C", "D", "E", "J", "F", "G", "H", "I"]
GROUP_OF = {"A": "pre", "B": "pre", "C": "pre", "D": "pre", "E": "pre", "J": "pre",
            "F": "secA", "G": "secA", "H": "secB", "I": "secC"}
GROUPS = {
    "pre": "Preliminary appraisal: the paper as a published object",
    "secA": "CASP Section A: Are the results valid?",
    "secB": "CASP Section B: What are the results?",
    "secC": "CASP Section C: Will the results help locally?",
}
WEIGHT_GROUP = {"G": "validity", "H": "validity", "F": "interpretation", "I": "interpretation",
                "C": "reporting", "D": "reporting", "E": "reporting", "J": "reporting",
                "A": "context", "B": "context"}

def cells(row):
    row = row.strip()
    assert row.startswith("|") and row.endswith("|"), row
    return [c.strip() for c in row[1:-1].split(" | ")]

def norm_header(h):
    h = h.lower()
    if h == "#": return "id"
    if h in ("item", "heading", "bias"): return "title"
    if h.startswith("what"): return "check"
    if h in ("good practice", "benchmark"): return "good"
    if h.startswith("red flag"): return "red"
    return h

parts, items = {}, []
cur_part = cur_sub = None
part_intro = {}
sub_note = {}
header = None
i = 0
while i < len(lines):
    ln = lines[i]
    m = re.match(r"^## Part ([A-K]): (.+)$", ln)
    if m:
        cur_part, cur_sub = m.group(1), None
        parts[cur_part] = {"id": cur_part, "title": m.group(2), "intro": "", "casp": ""}
        # intro paragraph = next non-empty line
        j = i + 1
        while j < len(lines) and not lines[j].strip(): j += 1
        if j < len(lines) and not lines[j].startswith(("|", "#")):
            parts[cur_part]["intro"] = lines[j].strip()
        header = None
    elif ln.startswith("## ") or ln.startswith("# "):
        cur_part = None if not ln.startswith("## Part") else cur_part
        cur_sub = None
        header = None
    elif ln.startswith("### ") and cur_part:
        cur_sub = ln[4:].strip()
        header = None
    elif ln.startswith("*CASP:") and cur_part:
        note = ln.strip().strip("*").strip()
        if cur_sub: sub_note[(cur_part, cur_sub)] = note
        else: parts[cur_part]["casp"] = note
    elif ln.startswith("| # |") and cur_part:
        header = [norm_header(h) for h in cells(ln)]
        i += 1  # skip separator
    elif header and re.match(r"^\| [A-K]\d+ \|", ln):
        vals = cells(ln)
        rec = dict(zip(header, vals))
        rec["part"] = cur_part
        rec["section"] = cur_sub or ""
        items.append(rec)
    elif not ln.startswith("|"):
        if ln.strip(): header = None if ln.startswith("#") else header
    i += 1

for it in items:
    it["casp"] = sub_note.get((it["part"], it["section"]), parts[it["part"]]["casp"])
    for k in ("check", "good", "red"):
        it.setdefault(k, "")

assert len(items) == 139, len(items)
ids = [it["id"] for it in items]
assert len(set(ids)) == len(ids)

# Fatal flaws (K-III)
def section_bullets(title):
    out, on = [], False
    for ln in lines:
        if ln.startswith("### ") or ln.startswith("## "):
            on = ln.strip().startswith(title)
            continue
        if on and ln.startswith("- "):
            out.append(ln[2:].strip())
    return out

fatal = section_bullets("### K-III")
assert len(fatal) == 7, fatal

# CASP checklists (2024). Short paraphrased labels: use with the official CASP forms.
CASP = {
    "rct": {"name": "Randomised controlled trials (RCTs)",
            "url": "https://casp-uk.net/casp-checklists/CASP-checklist-randomised-controlled-trials-RCT-2024.pdf",
            "sections": {"A": "Is the basic study design valid?", "B": "Was the study methodologically sound?",
                         "C": "What are the results?", "D": "Will the results help locally?"},
            "questions": [
                ["A", "1", "Clearly formulated research question (PICO)", ["F3", "F6", "C2", "D6", "G14"]],
                ["A", "2", "Assignment to interventions randomised (incl. concealment)", ["G19", "G20"]],
                ["A", "3", "All participants accounted for at the end (ITT, early stopping)", ["G25", "G29", "G30", "H1", "H2"]],
                ["B", "4a", "Participants blinded", ["G21"]],
                ["B", "4b", "Investigators blinded", ["G21"]],
                ["B", "4c", "Outcome assessors / analysts blinded", ["G21", "G17"]],
                ["B", "5", "Groups similar at baseline", ["G22", "H3"]],
                ["B", "6", "Same level of care apart from the intervention", ["G12", "G26"]],
                ["C", "7", "Effects reported comprehensively (incl. power calculation)", ["G8", "G33", "H4", "H5", "H6"]],
                ["C", "8", "Precision of the effect estimate reported", ["H5", "G31", "G34"]],
                ["C", "9", "Benefits outweigh harms and costs", ["H9", "H11"]],
                ["D", "10", "Applicable to your local population or context", ["I8"]],
                ["D", "11", "Greater value than existing interventions", ["I9", "I12", "I13"]],
            ]},
    "cohort": {"name": "Cohort studies",
               "url": "https://casp-uk.net/casp-checklists/CASP-checklist-cohort-study-2024.pdf",
               "sections": {"A": "Are the results valid?", "B": "What are the results?", "C": "Will the results help locally?"},
               "questions": [
                   ["A", "1", "Clearly focused issue", ["F3", "F6", "C2", "D6"]],
                   ["A", "2", "Cohort recruited in an acceptable way", ["G5", "G6", "G7", "G9"]],
                   ["A", "3", "Exposure accurately measured", ["G13", "G16"]],
                   ["A", "4", "Outcome accurately measured", ["G14", "G15", "G16", "G17", "G21"]],
                   ["A", "5a", "Important confounders identified", ["G23"]],
                   ["A", "5b", "Confounders accounted for in design or analysis", ["G23", "H7"]],
                   ["A", "6a", "Follow-up complete enough", ["G25", "G30", "H1"]],
                   ["A", "6b", "Follow-up long enough", ["G36", "H2"]],
                   ["B", "7", "What are the results (size of effect)?", ["G33", "H4", "H5", "H6"]],
                   ["B", "8", "How precise are the results?", ["H5", "G8", "G31", "G34"]],
                   ["B", "9", "Do you believe the results?", ["I5", "I6", "I7", "H9"]],
                   ["C", "10", "Applicable to the local population", ["I8"]],
                   ["C", "11", "Fits with other available evidence", ["F2", "I2", "B9"]],
                   ["C", "12", "Implications for practice", ["I9", "I12", "I13"]],
               ]},
    "casecontrol": {"name": "Case control studies",
                    "url": "https://casp-uk.net/casp-checklists/CASP-checklist-case-control-study-2024x.pdf",
                    "sections": {"A": "Are the results valid?", "B": "What are the results?", "C": "Will the results help locally?"},
                    "questions": [
                        ["A", "1", "Clearly focused issue", ["F3", "F6", "C2", "D6"]],
                        ["A", "2", "Appropriate method to answer the question", ["G1"]],
                        ["A", "3", "Cases recruited in an acceptable way", ["G5", "G6", "G7"]],
                        ["A", "4", "Controls selected in an acceptable way", ["G5", "G6", "G7", "G24"]],
                        ["A", "5", "Exposure accurately measured", ["G13", "G16", "G24"]],
                        ["A", "6a", "Groups similar apart from the exposure", ["G22", "H3"]],
                        ["A", "6b", "Confounding accounted for in design or analysis", ["G23", "H7"]],
                        ["B", "7", "Size of the effect", ["G33", "H4", "H5", "H6"]],
                        ["B", "8", "Precision of the estimate", ["H5", "G8", "G31"]],
                        ["B", "9", "Do you believe the results?", ["I5", "I6", "I7"]],
                        ["C", "10", "Applicable to your population", ["I8"]],
                        ["C", "11", "Fits with other available evidence", ["F2", "I2", "B9"]],
                    ]},
}
for k, c in CASP.items():
    for q in c["questions"]:
        for s in q[3]: assert s in ids, (k, s)

OTHER_DESIGNS = {
    "crosssectional": ["Cross-sectional studies", "https://casp-uk.net/casp-tools-checklists/"],
    "diagnostic": ["Diagnostic test studies", "https://casp-uk.net/casp-tools-checklists/"],
    "prediction": ["Clinical prediction rule", "https://casp-uk.net/casp-tools-checklists/"],
    "economic": ["Economic evaluation", "https://casp-uk.net/casp-tools-checklists/"],
    "sr": ["Systematic reviews (with or without meta-analysis)", "https://casp-uk.net/casp-checklists/CASP-checklist-systematic-reviews-checklist-2024.pdf"],
}

data = {
    "title": "Critical Appraisal Checklist for Quantitative Studies (CASP-based)",
    "version": "1.0.0",
    "groups": GROUPS,
    "partOrder": PART_ORDER,
    "groupOf": GROUP_OF,
    "weightGroupOf": WEIGHT_GROUP,
    "weights": {"validity": 0.5, "interpretation": 0.2, "reporting": 0.2, "context": 0.1},
    "parts": parts,
    "items": items,
    "fatalFlaws": fatal,
    "casp": CASP,
    "otherDesigns": OTHER_DESIGNS,
}

os.makedirs(f"{OUT}/data", exist_ok=True)
os.makedirs(f"{OUT}/checklists", exist_ok=True)
os.makedirs(f"{OUT}/docs", exist_ok=True)
json.dump(data, open(f"{OUT}/data/checklist.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- Markdown checklists ----------
FILES = [
    ("01-preliminary-appraisal.md", "pre", ["A", "B", "C", "D", "E", "J"]),
    ("02-casp-section-a-validity.md", "secA", ["F", "G"]),
    ("03-casp-section-b-results.md", "secB", ["H"]),
    ("04-casp-section-c-applicability.md", "secC", ["I"]),
]
RATING_LINE = "Rating: ☐ Yes ☐ Partly ☐ No ☐ Can't tell ☐ N/A · Evidence (page/table): ______"

def md_part(p):
    P = parts[p]
    out = [f"## Part {p}: {P['title']}", ""]
    if P["intro"]: out += [P["intro"], ""]
    if P["casp"]: out += [f"*{P['casp']}*", ""]
    sec = None
    for it in [x for x in items if x["part"] == p]:
        if it["section"] != sec:
            sec = it["section"]
            if sec:
                out += [f"### {sec}", ""]
                note = sub_note.get((p, sec))
                if note: out += [f"*{note}*", ""]
        out.append(f"- [ ] **{it['id']} · {it['title']}** — {it['check']}")
        if it["good"]: out.append(f"  - ✅ Good practice: {it['good']}")
        if it["red"]: out.append(f"  - 🚩 Red flags: {it['red']}")
        out.append(f"  - {RATING_LINE}")
    out.append("")
    return out

for fname, g, plist in FILES:
    out = [f"# {GROUPS[g]}", "",
           "Tick each item once you have checked it, rate it, and note where in the paper the evidence is. "
           "Full explanations, deep dives and worked examples are in the [guideline](../GUIDE.md).", ""]
    for p in plist: out += md_part(p)
    out += ["---", "[← Back to README](../README.md)", ""]
    open(f"{OUT}/checklists/{fname}", "w", encoding="utf-8").write("\n".join(out))

# CASP answer sheet file
out = ["# CASP answer sheet and overall judgement", "",
       "Answer each CASP question **Yes / No / Can't tell** with a reason, using the supporting items from the detailed checklists. "
       "Question labels are short paraphrases: always work from the official CASP 2024 checklist for your design.", ""]
for k, c in CASP.items():
    out += [f"## CASP: {c['name']}", "", f"Official checklist: <{c['url']}>", "",
            "| Section | Q | Issue | Yes / No / Can't tell | Reason (page, table, line) | Supporting items |",
            "| --- | --- | --- | --- | --- | --- |"]
    for s, q, label, sup in c["questions"]:
        out.append(f"| {s} | {q} | {label} |  |  | {', '.join(sup)} |")
    out.append("")
out += ["## Fatal flaws", "", "Any one of these lowers the verdict regardless of score:", ""]
out += [f"- [ ] {f}" for f in fatal]
out += ["", "## Verdict", "",
        "| Verdict | Criteria |", "| --- | --- |",
        "| High quality / low risk of bias | No fatal flaw; weighted score ≥ 75%; design-specific tool rates low risk |",
        "| Moderate quality / some concerns | No fatal flaw; weighted score 50–74% |",
        "| Low quality / high risk of bias | Any fatal flaw, or weighted score < 50% |", "",
        "Weights: internal validity (G, H) 50% · interpretation (F, I) 20% · reporting and transparency (C, D, E, J) 20% · authorship and publication context (A, B) 10%. "
        "Cut-offs are teaching conventions, not validated thresholds; CASP itself recommends no scoring system.", "",
        "## Applicability", "",
        "- [ ] Are the participants similar to my population (age, severity, comorbidities, setting, country, health system)?",
        "- [ ] Is the intervention feasible, affordable and acceptable here?",
        "- [ ] Were all patient-important outcomes considered, including harms and costs?",
        "- [ ] Do the likely benefits outweigh the harms and costs for my population?", "",
        "---", "[← Back to README](../README.md)", ""]
open(f"{OUT}/checklists/05-casp-answer-sheet-and-verdict.md", "w", encoding="utf-8").write("\n".join(out))

# ---------- Full guide with mermaid diagrams ----------
DESIGN_MERMAID = """```mermaid
flowchart TD
    Q1{"Does it pool the results<br/>of other studies?"} -- yes --> D1["Systematic review / meta-analysis<br/><i>CASP: systematic reviews</i>"]
    Q1 -- no --> Q2{"Did investigators assign the<br/>intervention at random?"}
    Q2 -- yes --> D2["Randomised controlled trial<br/><i>CASP: RCTs</i>"]
    Q2 -- no --> Q3{"Did investigators assign it,<br/>but not at random?"}
    Q3 -- yes --> D3["Non-randomised / quasi-experimental<br/><i>CASP: cohort (closest fit); ROBINS-I</i>"]
    Q3 -- no --> Q4{"Does it compare a test with<br/>a reference standard?"}
    Q4 -- yes --> D4["Diagnostic accuracy study<br/><i>CASP: diagnostic test studies</i>"]
    Q4 -- no --> Q5{"Is there no comparison group<br/>(cases or a sample described)?"}
    Q5 -- yes --> D5["Case report, case series or survey<br/><i>Descriptive; CASP cross-sectional or JBI</i>"]
    Q5 -- no --> Q6{"Were people grouped by exposure,<br/>then followed to the outcome?"}
    Q6 -- yes --> D6["Cohort study<br/><i>CASP: cohort studies</i>"]
    Q6 -- no --> Q7{"Were people grouped by outcome,<br/>with exposure traced back?"}
    Q7 -- yes --> D7["Case-control study<br/><i>CASP: case control studies</i>"]
    Q7 -- no --> D8["Analytical cross-sectional study<br/><i>CASP: cross-sectional studies</i>"]
```"""

SAMPLING_MERMAID = """```mermaid
flowchart TD
    R{"Did every unit in the population have a known,<br/>non-zero chance of selection (a sampling frame)?"}
    R -- yes --> P["<b>Probability sampling</b><br/>Results generalise with known sampling error"]
    R -- no --> N["<b>Non-probability sampling</b><br/>Generalise with caution; check who took part"]
    P --> P1["<b>Simple random</b><br/>Every unit drawn by chance from a full list<br/><i>Best; check the frame covered everyone</i>"]
    P --> P2["<b>Systematic</b><br/>Every k-th unit after a random start<br/><i>Fine unless the list has a repeating pattern</i>"]
    P --> P3["<b>Stratified random</b><br/>Random draws within strata (age, region)<br/><i>Check weights if sampling fractions differ</i>"]
    P --> P4["<b>Cluster or multistage</b><br/>Groups such as clinics sampled, then people<br/><i>Needs design effect and clustered analysis</i>"]
    N --> N1["<b>Consecutive</b><br/>Every eligible person over a set period<br/><i>Strongest non-probability option</i>"]
    N --> N2["<b>Convenience</b><br/>Whoever was easy to reach<br/><i>High risk of selection bias</i>"]
    N --> N3["<b>Purposive</b><br/>Chosen by judgement for a specific purpose<br/><i>Not for estimating prevalence</i>"]
    N --> N4["<b>Quota</b><br/>Fixed numbers per group, filled non-randomly<br/><i>Selection still biased</i>"]
    N --> N5["<b>Snowball</b><br/>Participants recruit people they know<br/><i>Networks overrepresented</i>"]
```"""

if "embedded content" not in text:
    g = None
else:
    g = text
    g = re.sub(r"^Dec 8, 2026 · @.*\n\n", "", g, flags=re.M)
    g = g.replace("# Critical Appraisal Guideline for Postgraduate Students",
                  "# Critical Appraisal Guideline for Postgraduate Students\n\n*Quantitative studies, organised around the CASP 2024 checklists. "
                  "Use with the [checklists](checklists/) or the [interactive checklist](https://thepalatinate.github.io/critical-appraisal-checklist/).*", 1)
    g = re.sub(r"&#91;embedded content: Study design decision tree[^\n]*", DESIGN_MERMAID, g)
    g = re.sub(r"&#91;embedded content: Sampling method decision tree[^\n]*", SAMPLING_MERMAID, g)
    g = g.replace("```latex", "```math")
    assert "embedded content" not in g
    open(f"{OUT}/GUIDE.md", "w", encoding="utf-8").write(g)

tpl = open(os.path.join(ROOT, "scripts", "template.html"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "scripts", "template.html")) else open("template.html", encoding="utf-8").read()
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
open(f"{OUT}/docs/index.html", "w", encoding="utf-8").write(tpl.replace("/*DATA*/null", js))
open(f"{OUT}/docs/.nojekyll", "w").write("")
print(len(items), "items;", len(parts), "parts")
