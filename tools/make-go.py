#!/usr/bin/env python3
"""Generate go/<key>.html redirect stubs from the activity proposal table."""
import os, re, sys

TABLE = os.path.expanduser(
    "~/repos/Jove-Workbook/book/proposed-activities-table.md")
OUT   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "go")
COLAB = ("https://colab.research.google.com/github/ganeshutah/Jove/blob/"
         "master/Concept-Notebooks/{path}/{name}.ipynb")
STOP = {"the","a","an","and","of","for","to","in","is","as","on","by","with",
        "its","it","are","be","how","why","what","do","does","not","via","from"}

# Hand-chosen keys, where the automatic one is misleading or confusable with
# another. Keyed by notebook folder name. Once a key is printed in the book,
# never change it.
OVERRIDE = {
  "Concept-DFA-As-String-Classifier":       "4-classifier",
  "Concept-RE-As-Its-Own-State":            "10-re-as-state",
  "Concept-Hard-To-Solve-Easy-To-Check":    "16-easy-to-check",
  "Concept-Tale-Of-Three-Parsers":          "12-three-parsers",
  "Concept-High-Level-Proof-Sketches":      "14-proof-sketches",
  "Concept-From-Decision-Tree-To-BDD":      "17-tree-to-bdd",
  "Concept-Verification-By-Construction-Twice": "5-build-twice",
  "Concept-FA-PDA-LBA-As-Simplified-TMs":   "1-simplified-tms",
  "Concept-Exponential-Blow-Up-NFA2RE":     "9-blow-up",
  # distinguish from 0-demorgan (Concept-DeMorgan-And-Contrapositive)
  "Concept-Contrapositive-And-Contradiction": "0-contradiction",
}

# Short links that are not Jove activity notebooks. These are written by hand
# and listed in KEYS.md so the index is complete.
MANUAL = {
  "book":  ("Automata and Computability, Activity Edition (PDF)",
            "https://drive.google.com/file/d/17ezRWes7OkszARizFBPOqwUUqrGj8h6Q/view?usp=sharing"),
  "codac": ("Correct Data Compression Workshop (CoDaC)",
            "https://sites.google.com/gcloud.utah.edu/codac/home"),
}

# The course notebooks that the book's existing yellow activity boxes already
# point at (For_CS3100_Fall2024 and two one-off files). Key -> (label, path in
# the ganeshutah/Jove repo). Notebooks open in Colab; .py files open on GitHub.
# Once a key is printed in the book, never change it.
COURSE = {
  "0-overview":             ("Overview of CS3100", "For_CS3100_Fall2024/00_Overview_Of_CS3100/Overview_Of_CS3100.ipynb"),
  "1-diophantine-lab":      ("Diophantine equations", "For_CS3100_Fall2024/01_Computability_Languages/1b_Diophantine.ipynb"),
  "2-language-basics":      ("Language basics", "For_CS3100_Fall2024/01_Computability_Languages/1c_Language_Basics.ipynb"),
  "2-language-details":     ("Language details", "For_CS3100_Fall2024/01_Computability_Languages/1d_Language_Details.ipynb"),
  "3-langdef-py":           ("LangDef.py, the language library", "jove/LangDef.py"),
  "3-lexicographic-order":  ("Lexicographic order", "For_CS3100_Fall2024/01_Computability_Languages/1f_lexlt.ipynb"),
  "4-basic-dfa":            ("Basic DFA", "For_CS3100_Fall2024/02_Basic_DFA/Basic_DFA.ipynb"),
  "5-dfa-illustrations":    ("DFA illustrations", "For_CS3100_Fall2024/03_Advanced_DFA/DFA-Illustrations.ipynb"),
  "6-dfa-algorithms":       ("DFA algorithms", "For_CS3100_Fall2024/03_Advanced_DFA/DFA_Algorithms.ipynb"),
  "7-basic-nfa":            ("Basic NFA", "For_CS3100_Fall2024/04_NFA/Basic_NFA.ipynb"),
  "7-nfa-tutorial":         ("NFA tutorial", "For_CS3100_Fall2024/04_NFA/NFA_Tutorial.ipynb"),
  "7-nfa-operations":       ("NFA operations", "For_CS3100_Fall2024/04_NFA/NFA_Operations.ipynb"),
  "7-basic-nfa2dfa":        ("Basic NFA to DFA", "For_CS3100_Fall2024/05_NFA2DFA/Basic_NFA2DFA.ipynb"),
  "7-every-3block-has-2":   ("Every 3-block has two", "For_CS3100_Fall2024/05_NFA2DFA/Every_3Block_Has2.ipynb"),
  "8-reglang-tutorial":     ("Regular language tutorial", "For_CS3100_Fall2024/06_RE/RegLang_Tutorial.ipynb"),
  "8-postage-stamp-test":   ("Postage stamp test", "For_CS3100_Fall2024/06_RE/Postage_Stamp_Test.ipynb"),
  "9-re-exercises":         ("RE exercises", "For_CS3100_Fall2024/08_Min_DFA/RE_Exercises_For_Quiz5.ipynb"),
  "10-derivatives-lab":     ("Derivatives, worked through", "For_CS3100_Fall2024/15_Derivatives/CH10_Derivatives_Chatty.ipynb"),
  "11-calculator-ptree":    ("Calculator with parse-tree drawing", "For_CS3100_Fall2024/11_CFG/Calculator_with_Parse_Tree_Drawing.ipynb"),
  "11-re2nfa-ptree":        ("RE to NFA with parse trees", "For_CS3100_Fall2024/11_CFG/RE2_NFA_PT.ipynb"),
  "12-pda-lab":             ("Pushdown automata", "For_CS3100_Fall2024/10_PDA/CH12.ipynb"),
  "12-pda-exercises":       ("PDA exercises", "For_CS3100_Fall2024/10_PDA/PDA_Exs_Lec19.ipynb"),
  "12-pda-examples":        ("PDA examples", "For_CS3100_Fall2024/10_PDA/pdas_lec15.ipynb"),
  "13-tm-examples":         ("Turing machine examples", "For_CS3100_Fall2024/17_DTMs_and_NDTMs/CH13-TM-Examples.ipynb"),
  "13-tm-illustrations":    ("Turing machine illustrations", "For_CS3100_Fall2024/18_More_TM_Exs/TM_Illustrations_Lec21.ipynb"),
  "15-algorithms-pcp":      ("Algorithms, procedures and PCP", "For_CS3100_Fall2024/19_Algo_Proc_PCP/CH15.ipynb"),
  "17-bdd-npc":             ("BDDs and NP-completeness", "BDD/BDD_NPC.ipynb"),
  "18-church-turing":       ("The Church-Turing thesis", "For_CS3100_Fall2024/21_NPC_Lambda/CH18_Church_Turing.ipynb"),
}

# SOS companion notebooks.  These live INSIDE a concept folder as
# <Concept>-SOS.ipynb, so the notebook name is not the folder name and the
# COLAB template above does not fit them -- hence their own table.
# Key -> (label, path under Concept-Notebooks/).
# Keys are kept to <= 24 characters: that is what fits on the second line of
# a margin link (see jove-golinks.tex).  Once printed in the book, never change.
SOS = {
  "4-dfa-sos":  ("A DFA as SOS derivation rules",
                 "Chapter4-DFA/Concept-Designing-A-DFA/"
                 "Concept-Designing-A-DFA-SOS.ipynb"),
  "7-nfa-sos":  ("An NFA as two SOS systems: small-step and big-step Eclosure",
                 "Chapter7-NFA/Concept-Subset-Construction/"
                 "Concept-Subset-Construction-SOS.ipynb"),
  "12-pda-sos": ("A PDA as SOS derivation rules",
                 "Chapter12-PDA/Concept-PDA-Basics/"
                 "Concept-PDA-Basics-SOS.ipynb"),
  # Not a companion: a full concept notebook (Chapter 8, concept 14) whose
  # subject happens to be SOS.  It is listed here rather than in the
  # proposal table because the table leaves it unplaced, so the generator
  # that reads the table would never mint a key for it.
  "8-sos-morse": ("SOS in Morse, corrected one bit at a time",
                  "Chapter8-RE/Concept-SOS-Morse-Code-One-Bit-Correcting/"
                  "Concept-SOS-Morse-Code-One-Bit-Correcting.ipynb"),
}

GITHUB = "https://github.com/ganeshutah/Jove/blob/master/%s"
# Concept notebooks keyed directly rather than through the proposal table,
# because the table leaves them unplaced and the generator only mints keys
# for notebooks the table lists.
EXTRA = {
  # The GPT / transformer thread. One key only: this is the lead notebook
  # (Chapter 6, concept 13); the other two follow it as concepts 14 and 15,
  # so nav() and the chapter README carry a reader on from here.
  "6-karpathy-gpt": ("Karpathy's GPT as a Markov chain, learning a Jove DFA",
                     "Concept-Notebooks/Chapter6-DFAOps/"
                     "Concept-Karpathy-GPT-On-A-Jove-DFA/"
                     "Concept-Karpathy-GPT-On-A-Jove-DFA.ipynb"),
  # The reader's guide to the pure-Python PCP solver that replaced the
  # Linux-only binary -- quick start, API, how it works. Better than
  # landing someone on the module source. course_url() sends anything
  # that is not a .ipynb to the GitHub blob view, which renders Markdown.
  "15-pcp-solver": ("Jove's PCP solver: how to use it, and how it works",
                    "Concept-Notebooks/Chapter15-PCP/PCP-Solver/"
                    "PCP-Solver-Doc.md"),
}

# Both tables point into Concept-Notebooks/ and open in Colab.
NB_COLAB = ("https://colab.research.google.com/github/ganeshutah/Jove/blob/"
             "master/Concept-Notebooks/%s")
COLAB_REPO = ("https://colab.research.google.com/github/ganeshutah/Jove/blob/"
              "master/%s")

def course_url(path):
    return (COLAB_REPO if path.endswith(".ipynb") else GITHUB) % path


def key(nb):
    ch, folder = nb.split("/")
    if folder in OVERRIDE:
        return OVERRIDE[folder]
    num = "0" if ch == "Basics" else re.match(r"Chapter(\d+)", ch).group(1)
    words = [w for w in folder.replace("Concept-", "").split("-")
             if w.lower() not in STOP]
    words = words[:2] if len(" ".join(words[:2])) <= 22 else words[:1]
    return "%s-%s" % (num, "-".join(w.lower() for w in words))

nbs = []
for line in open(TABLE):
    if re.match(r"^\| \d+ \| \d+ \|", line):
        nbs += re.findall(r"`((?:Basics|Chapter[\w-]+)/Concept-[\w-]+)`", line)

# Build the key table, never dropping a notebook: if two ever collide, the
# second gets a -2 suffix rather than vanishing.
seen = {}
for nb in sorted(set(nbs)):
    k, n = key(nb), 1
    while k in seen:
        n += 1
        k = "%s-%d" % (key(nb), n)
    seen[k] = nb
    if n > 1:
        print("note: %s collided; using key %s" % (nb.split("/")[1], k))

assert len(seen) == len(set(nbs)), "a notebook was dropped"

clash = (set(seen) | set(MANUAL)) & set(COURSE)
assert not clash, "key collision: %s" % sorted(clash)
assert not (set(seen) & set(MANUAL)), "key collision with MANUAL"
for name, tbl in (("SOS", SOS), ("EXTRA", EXTRA)):
    clash = set(tbl) & (set(seen) | set(MANUAL) | set(COURSE))
    assert not clash, "key collision with %s: %s" % (name, sorted(clash))
    over = [k for k in tbl if len(k) > 24]
    assert not over, "%s key too long for a margin line: %s" % (name, over)
assert not (set(SOS) & set(EXTRA)), "SOS/EXTRA key collision"

os.makedirs(OUT, exist_ok=True)
rows = []
for k, nb in sorted(seen.items()):
    url = COLAB.format(path=nb, name=nb.split("/")[1])
    with open(os.path.join(OUT, k + ".html"), "w") as fh:
        fh.write(
            '<!doctype html>\n<html lang="en">\n<head>\n'
            '<meta charset="utf-8">\n'
            '<title>Jove activity: %s</title>\n'
            '<link rel="canonical" href="%s">\n'
            '<meta http-equiv="refresh" content="0; url=%s">\n'
            '</head>\n<body>\n'
            '<p>Taking you to the Jove notebook for <b>%s</b>.</p>\n'
            '<p>If nothing happens, <a href="%s">open it here</a>.</p>\n'
            '</body>\n</html>\n' % (k, url, url, nb.split("/")[1], url))
    rows.append((k, nb, url))

with open(os.path.join(OUT, "KEYS.md"), "w") as fh:
    fh.write("---\nlayout: page\ntitle: Short links\n---\n\n")
    fh.write("Every `go/` short link on this site. Once one is printed in the\n"
             "book it is permanent, so these names do not change.\n\n")
    fh.write("## Other links\n\n| Short link | Goes to |\n|---|---|\n")
    for k, (what, url) in sorted(MANUAL.items()):
        fh.write("| [`go/%s`](/go/%s) | [%s](%s) |\n" % (k, k, what, url))
    fh.write("\n## Jove activity notebooks\n\n")
    fh.write("| Short link | Notebook |\n|---|---|\n")
    for k, nb, url in rows:
        fh.write("| [`go/%s`](/go/%s) | [%s](%s) |\n"
                 % (k, k, nb.split("/")[1], url))
    fh.write("\n## SOS transition-system notebooks\n\n")
    fh.write("| Short link | Notebook |\n|---|---|\n")
    for k in sorted(SOS, key=lambda x: (int(x.split("-")[0]), x)):
        what, path = SOS[k]
        fh.write("| [`go/%s`](/go/%s) | [%s](%s) |\n"
                 % (k, k, what, NB_COLAB % path))
    fh.write("\n## Other concept notebooks\n\n")
    fh.write("| Short link | Notebook |\n|---|---|\n")
    for k in sorted(EXTRA, key=lambda x: (int(x.split("-")[0]), x)):
        what, path = EXTRA[k]
        fh.write("| [`go/%s`](/go/%s) | [%s](%s) |\n"
                 % (k, k, what, course_url(path)))
    fh.write("\n## Course notebooks linked from the book's activity boxes\n\n")
    fh.write("| Short link | Notebook |\n|---|---|\n")
    for k in sorted(COURSE, key=lambda x: (int(x.split("-")[0]), x)):
        what, path = COURSE[k]
        fh.write("| [`go/%s`](/go/%s) | [%s](%s) |\n"
                 % (k, k, what, course_url(path)))

for k, (what, path) in list(SOS.items()) + list(EXTRA.items()):
    url = NB_COLAB % path if k in SOS else course_url(path)
    with open(os.path.join(OUT, k + ".html"), "w") as fh:
        fh.write(
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<title>Jove SOS notebook: %s</title>\n<link rel="canonical" href="%s">\n'
            '<meta http-equiv="refresh" content="0; url=%s">\n</head>\n<body>\n'
            '<p>Taking you to <b>%s</b>.</p>\n'
            '<p>If nothing happens, <a href="%s">open it here</a>.</p>\n'
            '</body>\n</html>\n' % (k, url, url, what, url))

for k, (what, path) in COURSE.items():
    url = course_url(path)
    with open(os.path.join(OUT, k + ".html"), "w") as fh:
        fh.write(
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<title>Jove activity: %s</title>\n<link rel="canonical" href="%s">\n'
            '<meta http-equiv="refresh" content="0; url=%s">\n</head>\n<body>\n'
            '<p>Taking you to <b>%s</b>.</p>\n'
            '<p>If nothing happens, <a href="%s">open it here</a>.</p>\n'
            '</body>\n</html>\n' % (k, url, url, what, url))

for k, (what, url) in MANUAL.items():
    with open(os.path.join(OUT, k + ".html"), "w") as fh:
        fh.write(
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<title>%s</title>\n<link rel="canonical" href="%s">\n'
            '<meta http-equiv="refresh" content="0; url=%s">\n</head>\n<body>\n'
            '<p>Taking you to <b>%s</b>.</p>\n'
            '<p>If nothing happens, <a href="%s">open it here</a>.</p>\n'
            '</body>\n</html>\n' % (what, url, url, what, url))

print("wrote %d concept, %d SOS, %d extra, %d course and %d other "
      "redirects into %s"
      % (len(rows), len(SOS), len(EXTRA), len(COURSE), len(MANUAL),
         os.path.normpath(OUT)))
