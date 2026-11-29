"""Build the course page pieces from the files in course/ and slides/.

Quarto runs this before every render (see pre-render in _quarto.yml), so the
schedule, podcast list, assignment list and the data behind "This Week" are
always rebuilt from the CSV files. Nothing here needs to be edited by hand.

Inputs:
  course/schedule.csv     one row per class day (n,date,week,kind,topic,before,due,link,note)
                          kind: class, activity, project, off, final
                          before: "ep:1-5" for Card-ography episodes, or plain text
                          due: names from course/assignments.csv
                          link: page slug for that day's in-class activity
  course/assignments.csv  due name -> page slug, title, group
  course/episodes.csv     Card-ography episodes
  slides/YYYY-MM-DD.pdf   optional; linked from the schedule once the day arrives

Outputs (all git-ignored):
  _generated/*.md    raw HTML blocks included by the pages
  assets/course.js   window.COURSE, read by assets/site.js in the browser
"""

import csv
import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COURSE = ROOT / "course"
GEN = ROOT / "_generated"

# Ink colors for the title band, one picked per page.
BAND_COLORS = ["#9C5B2E", "#2F6EA5", "#C8352B", "#3E7B2E", "#6B4E9B"]


def read_csv(name):
    with open(COURSE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(s or "", quote=True)


def day_label(iso):
    if not iso:
        return "Exam period"
    d = dt.date.fromisoformat(iso)
    return f"{d:%a %b} {d.day}"


def raw(html_text):
    return "```{=html}\n" + html_text + "\n```\n"


def main():
    GEN.mkdir(exist_ok=True)
    schedule = read_csv("schedule.csv")
    assignments = {a["due"]: a for a in read_csv("assignments.csv")}
    episodes = read_csv("episodes.csv")

    slides = {}
    for p in sorted((ROOT / "slides").glob("*")) if (ROOT / "slides").exists() else []:
        m = re.match(r"(\d{4}-\d{2}-\d{2})", p.name)
        if m and p.suffix.lower() in (".pdf", ".pptx"):
            if m.group(1) not in slides or p.suffix.lower() == ".pdf":
                slides[m.group(1)] = f"slides/{p.name}"

    def before_items(field):
        field = (field or "").strip()
        if not field:
            return []
        m = re.match(r"ep:(\d+)-(\d+)", field)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            return [{"title": f"Card-ography, Episodes {a}–{b}", "href": f"podcast.html#ep-{a}", "eps": [a, b]}]
        return [{"title": field, "href": ""}]

    def due_items(field):
        out = []
        for d in filter(None, (s.strip() for s in (field or "").split(";"))):
            a = assignments.get(d, {})
            slug = a.get("slug", "")
            out.append({"title": a.get("title", d), "href": f"{slug}.html" if slug else "", "group": a.get("group", "")})
        return out

    rows = []
    for s in schedule:
        rows.append({
            "n": s["n"], "date": s["date"], "week": s["week"], "kind": s["kind"],
            "topic": s["topic"], "note": s["note"], "label": day_label(s["date"]),
            "before": before_items(s["before"]), "due": due_items(s["due"]),
            "link": f'{s["link"]}.html' if s["link"] else "",
            "slides": slides.get(s["date"], ""),
        })

    def links(items):
        return "<br>".join(f'<a href="{esc(i["href"])}">{esc(i["title"])}</a>' if i["href"] else esc(i["title"])
                           for i in items)

    # ---- Schedule table -------------------------------------------------
    out = ['<div class="schedule-scroll"><table class="schedule" data-quarto-disable-processing="true">',
           '<thead><tr><th>Date</th><th>Class</th><th>Topic</th><th>Listen Before Class</th><th>Due</th></tr></thead><tbody>']
    cur_week = None
    for r in rows:
        if r["week"] and r["week"] != cur_week:
            cur_week = r["week"]
            out.append(f'<tr class="unit"><td colspan="5"><span class="unit-no">Week</span>{esc(cur_week)}</td></tr>')
        k = r["kind"]
        if k == "off":
            out.append(f'<tr class="k-off"><td>{esc(r["label"])}</td><td></td>'
                       f'<td colspan="2"><em>{esc(r["topic"])}</em></td><td>{links(r["due"])}</td></tr>')
            continue
        if k == "final":
            out.append(f'<tr class="unit"><td colspan="5">Finals</td></tr>'
                       f'<tr class="k-final"><td>TBD</td><td class="concept">Final</td><td><b>{esc(r["topic"])}</b>'
                       f'<span class="row-links muted">{esc(r["note"])}</span></td><td></td><td></td></tr>')
            continue
        topic = f'<b>{esc(r["topic"])}</b>'
        extra = []
        if r["link"]:
            extra.append(f'<a href="{esc(r["link"])}">Activity instructions</a>' if r["link"] != "final_project.html"
                         else '<a href="final_project.html">Final project</a>')
        if r["slides"]:
            extra.append(f'<a class="slides-link" data-date="{r["date"]}" href="{esc(r["slides"])}">Slides</a>')
        if extra:
            topic += '<span class="row-links">' + "".join(extra) + '</span>'
        out.append(f'<tr class="k-{k}" data-date="{r["date"]}"><td>{esc(r["label"])}</td>'
                   f'<td class="concept">{esc(r["n"])}</td><td>{topic}</td>'
                   f'<td>{links(r["before"])}</td><td>{links(r["due"])}</td></tr>')
    out.append("</tbody></table></div>")
    (GEN / "schedule.md").write_text(raw("\n".join(out)), encoding="utf-8")

    # ---- Podcast list -----------------------------------------------------
    listen_by = {}
    for r in rows:
        for it in r["before"]:
            if "eps" in it:
                for e in range(it["eps"][0], it["eps"][1] + 1):
                    listen_by[e] = r["label"]
    out = ['<table class="plain-list episodes" data-quarto-disable-processing="true"><tbody>']
    for e in episodes:
        n = int(e["n"])
        out.append(f'<tr id="ep-{n}"><td class="num">{n}</td><td><b>{esc(e["title"])}</b>'
                   f'<audio controls preload="none" src="{esc(e["audio"])}"></audio></td>'
                   f'<td class="muted">Before {esc(listen_by.get(n, ""))}</td></tr>')
    out.append("</tbody></table>")
    (GEN / "podcast.md").write_text(raw("\n".join(out)), encoding="utf-8")

    # ---- Assignment list --------------------------------------------------
    due_on = {}
    for r in rows:
        for d in r["due"]:
            due_on.setdefault(d["title"], r["label"])
    out = ['<table class="plain-list" data-quarto-disable-processing="true"><tbody>']
    i = 0
    for a in assignments.values():
        if a["group"] != "assignment":
            continue
        i += 1
        out.append(f'<tr><td class="num">{i}</td><td><a href="{a["slug"]}.html">{esc(a["title"])}</a></td>'
                   f'<td>due {esc(due_on.get(a["title"], "TBD"))}</td></tr>')
    out.append("</tbody></table>")
    (GEN / "assignments.md").write_text(raw("\n".join(out)), encoding="utf-8")

    # ---- In-class activity list ---------------------------------------------
    seen, out = {}, ['<table class="plain-list" data-quarto-disable-processing="true"><tbody>']
    for r in rows:
        if r["link"] and r["link"] != "final_project.html":
            seen.setdefault(r["link"], []).append(r)
    for i, (href, rs) in enumerate(seen.items(), 1):
        title = re.sub(r"^Activity: |, day \d$", "", rs[0]["topic"])
        days = ", ".join(x["label"] for x in rs)
        out.append(f'<tr><td class="num">{i}</td><td><a href="{href}">{esc(title)}</a></td><td class="muted">{esc(days)}</td></tr>')
    out.append("</tbody></table>")
    (GEN / "activities.md").write_text(raw("\n".join(out)), encoding="utf-8")

    # ---- This week section shell (filled in by site.js) -------------------
    svg = (ROOT / "assets" / "rhumb.svg").read_text(encoding="utf-8")
    week = (f'<section id="this-week" class="this-week">{svg}'
            '<div class="week-head"><h1>This Week</h1><span class="week-label"></span>'
            '</div><div class="week-days"></div></section>')
    (GEN / "week.md").write_text(raw(week), encoding="utf-8")

    # ---- Data for the browser ---------------------------------------------
    data = {"rows": rows, "background": svg, "bandColors": BAND_COLORS}
    (ROOT / "assets" / "course.js").write_text(
        "window.COURSE = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"build_course: {sum(1 for r in rows if r['n'])} meetings, {len(episodes)} episodes, {len(slides)} slide decks")


if __name__ == "__main__":
    main()
