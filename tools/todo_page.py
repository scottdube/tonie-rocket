#!/usr/bin/env python3
"""Build the tickable checklist page from docs/todo.md (Scott, 2026-12-15).

The file stays the master list. The page (a private Claude artifact) embeds the
items; a tick on the page is saved in the artifact's db as ticks/<id>
{done, at}, and Claude copies the ticks back into todo.md with
`todo_page.py --apply ticks.json`, then rebuilds and republishes the page.

id = first 12 hex of sha1 of the item's first line with its checkbox removed,
so rewording the START of an item gives it a new id (its page tick is then
dropped, which is why ticks are synced back before todo.md is reworded).

Rejected: a GitHub issue task list (the repo is public, so the list would be
public, and the issue would become the master copy); editing todo.md through a
page (a page cannot write to the repo).
"""
import hashlib, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODO = os.path.join(ROOT, "docs", "todo.md")
OUT = os.path.join(ROOT, "tools", "todo-page", "index.html")
ITEM = re.compile(r"^- \[([ xX])\] (.*)$")


def item_id(first_line):
    return hashlib.sha1(first_line.strip().encode()).hexdigest()[:12]


def parse(text):
    sections, cur, last = [], None, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = {"title": line[3:].strip(), "rows": []}
            sections.append(cur)
            last = None
            continue
        if cur is None:
            continue
        m = ITEM.match(line)
        if m:
            last = {"k": "item", "id": item_id(m.group(2)), "done": m.group(1) != " ",
                    "text": m.group(2), "more": []}
            cur["rows"].append(last)
        elif line.startswith("      ") and last is not None:
            # wrapped text joins the item; numbered steps (and all after) go
            # under Details
            cont = line[6:]
            if last["more"] or re.match(r"\d+\. ", cont):
                last["more"].append(cont)
            else:
                last["text"] += " " + cont.strip()
        elif line.strip():
            last = None
            t = line.strip()
            cur["rows"].append({"k": "note" if t.endswith(".") else "sub", "text": t})
    return sections


def build():
    secs = parse(open(TODO).read())
    tpl = open(os.path.join(ROOT, "tools", "todo_page.html")).read()
    data = json.dumps(secs).replace("<", "\\u003c")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write(tpl.replace("/*DATA*/null", data))
    n = sum(1 for s in secs for r in s["rows"] if r["k"] == "item")
    print("wrote %s (%d items)" % (OUT, n))


def apply(path):
    """ticks.json = {id: done_bool}; rewrite the matching boxes in todo.md."""
    ticks = json.load(open(path))
    lines = open(TODO).read().split("\n")
    changed = []
    for i, line in enumerate(lines):
        m = ITEM.match(line)
        if not m:
            continue
        iid = item_id(m.group(2))
        if iid in ticks:
            want = "x" if ticks[iid] else " "
            have = "x" if m.group(1) != " " else " "
            if want != have:
                lines[i] = "- [%s] %s" % (want, m.group(2))
                changed.append(("TICK  " if want == "x" else "UNTICK") + " " + m.group(2)[:90])
    open(TODO, "w").write("\n".join(lines))
    unknown = set(ticks) - {item_id(ITEM.match(l).group(2)) for l in lines if ITEM.match(l)}
    for c in changed:
        print(c)
    print("%d changed; %d tick ids not in todo.md (item reworded?): %s"
          % (len(changed), len(unknown), " ".join(sorted(unknown))))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--apply":
        apply(sys.argv[2])
    build()
