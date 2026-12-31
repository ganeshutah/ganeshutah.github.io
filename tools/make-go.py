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

for k, (what, url) in MANUAL.items():
    with open(os.path.join(OUT, k + ".html"), "w") as fh:
        fh.write(
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<title>%s</title>\n<link rel="canonical" href="%s">\n'
            '<meta http-equiv="refresh" content="0; url=%s">\n</head>\n<body>\n'
            '<p>Taking you to <b>%s</b>.</p>\n'
            '<p>If nothing happens, <a href="%s">open it here</a>.</p>\n'
            '</body>\n</html>\n' % (what, url, url, what, url))

print("wrote %d activity redirects and %d other links into %s"
      % (len(rows), len(MANUAL), os.path.normpath(OUT)))
