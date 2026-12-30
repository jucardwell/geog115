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
  course/episodes.csv     Card-ography episodes, in listening order (a host = a student
                          episode); links are "label|url ;; label|url"
  course/drafts.txt       page slugs that are not approved yet, one per line
  slides/YYYY-MM-DD.pdf   optional; linked from the schedule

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
BAND_COLORS = ["#9C5B2E", "#2F6EA5", "#356A27", "#C8352B", "#6B4E9B", "#1F7A7A", "#B07A1A", "#4A5A6A"]


def read_csv(name):
    with open(COURSE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


PROJECTS = {"propaganda_map", "worldview_workshop", "county_demographics_map", "campus_navigation_map", "spatial_analysis_policy"}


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

    # Google Drive links to the class decks, written by the slides thread:
    # course/slide_links.csv, or ../slides/slide_links.csv beside the source
    # folder in the project files (columns n,title,url; n = schedule n).
    for links_file in (COURSE / "slide_links.csv", ROOT.parent / "slides" / "slide_links.csv"):
        if links_file.exists():
            with open(links_file, newline="", encoding="utf-8") as f:
                by_n = {r["n"].strip().lstrip("0"): r["url"].strip() for r in csv.DictReader(f) if r.get("url")}
            for s in schedule:
                if s["n"] in by_n and s["date"]:
                    slides[s["date"]] = by_n[s["n"]]
            break

    def before_items(field):
        field = (field or "").strip()
        if not field:
            return []
        out = []
        for part in filter(None, (x.strip() for x in field.split(";"))):
            m = re.match(r"ep:(\d+)-(\d+)$", part)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                out.append({"title": f"Card-ography, Episodes {a}–{b}", "href": f"podcast.html#ep-{a}", "eps": [a, b]})
            else:
                out.append({"title": part, "href": ""})
        return out

    def due_items(field):
        out = []
        for d in filter(None, (s.strip() for s in (field or "").split(";"))):
            a = assignments.get(d, {})
            slug = a.get("slug", "")
            out.append({"title": a.get("title", d), "href": f"{slug}.html" if slug else "", "group": a.get("group", "")})
        return out

    # Parts of the course, each with its own map ink (course/units.csv).
    units = read_csv("units.csv") if (COURSE / "units.csv").exists() else []
    def unit_for(n):
        u = None
        for x in units:
            if n and n.isdigit() and int(n) >= int(x["first_n"]):
                u = x
        return u

    rows = []
    last_unit = units[0] if units else None
    for s in schedule:
        last_unit = unit_for(s["n"]) or last_unit
        rows.append({
            "n": s["n"], "date": s["date"], "week": s["week"], "kind": s["kind"],
            "topic": s["topic"], "note": s["note"], "label": day_label(s["date"]),
            "before": before_items(s["before"]), "due": due_items(s["due"]),
            "link": f'{s["link"]}.html' if s["link"] else "",
            "slides": slides.get(s["date"], ""),
            "unit": units.index(last_unit) if last_unit else 0,
        })

    def links(items):
        return "<br>".join(f'<a href="{esc(i["href"])}">{esc(i["title"])}</a>' if i["href"] else esc(i["title"])
                           for i in items)

    # ---- Schedule table -------------------------------------------------
    # Map-legend symbols for each kind of day.
    SYM = {
        "class": ('Class', '<circle cx="9" cy="9" r="6.5" fill="#fff" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="9" r="2.4" fill="currentColor"/>'),
        "activity": ('In-class activity', '<path d="M9 2.5 L16 15 H2 Z" fill="#fff" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="9" cy="10.5" r="1.8" fill="currentColor"/>'),
        "project": ('Final project day', '<path d="M4 16 V2.5" stroke="currentColor" stroke-width="2"/><path d="M5 3 H15 L12.5 6.5 L15 10 H5 Z" fill="currentColor"/>'),
        "off": ('No class', '<rect x="2.5" y="2.5" width="13" height="13" fill="#fff" stroke="currentColor" stroke-width="1.5"/><path d="M3 11 L11 3 M3 15 L15 3 M7 15 L15 7" stroke="currentColor" stroke-width="1.2"/>'),
        "final": ('Final exam', '<path d="M9 1.8 L11.1 6.6 L16.3 7 L12.3 10.4 L13.6 15.5 L9 12.7 L4.4 15.5 L5.7 10.4 L1.7 7 L6.9 6.6 Z" fill="currentColor"/>'),
    }
    def sym(kind):
        title, body = SYM.get(kind, SYM["class"])
        return f'<svg class="lg-sym" viewBox="0 0 18 18" width="18" height="18" role="img" aria-label="{title}"><title>{title}</title>{body}</svg>'

    legend = ['<div class="legend-box" data-quarto-disable-processing="true"><div class="legend-title">Legend</div><div class="legend-cols"><ul>']
    for k in ("class", "activity", "project", "off", "final"):
        legend.append(f'<li>{sym(k)}<span>{SYM[k][0]}</span></li>')
    legend.append('</ul><ul>')
    for u in units:
        legend.append(f'<li><span class="ink-swatch" style="background:{u["color"]}"></span><span><b>{esc(u["part"])}</b> {esc(u["name"])}</span></li>')
    legend.append('</ul></div></div>')

    def page_title(href):
        page = ROOT / href.replace(".html", ".qmd")
        m = re.search(r'^title:\s*"(.+)"', page.read_text(encoding="utf-8"), re.M) if page.exists() else None
        return m.group(1) if m else ""

    def activity_cell(href):
        if not href:
            return ""
        return f'<a href="{esc(href)}">{esc(page_title(href) or "Activity instructions")}</a>'

    out = ['<div class="schedule-scroll"><table class="schedule" data-quarto-disable-processing="true">',
           '<thead><tr><th>Date</th><th>Class</th><th>Topic</th><th>In-Class Activity</th><th>Listen Before Class</th><th>Due</th></tr></thead><tbody>']
    cur_week, cur_unit = None, None
    for r in rows:
        ink = units[r["unit"]]["color"] if units else "#9C5B2E"
        if units and r["kind"] != "final" and r["unit"] != cur_unit:
            cur_unit = r["unit"]
            u = units[cur_unit]
            out.append(f'<tr class="part" style="--ink:{ink}"><td colspan="6"><span>{esc(u["part"])}</span>{esc(u["name"])}</td></tr>')
        if r["week"] and r["week"] != cur_week:
            cur_week = r["week"]
            out.append(f'<tr class="unit" style="--ink:{ink}"><td colspan="6"><span class="unit-no">Week</span>{esc(cur_week)}</td></tr>')
        k = r["kind"]
        if k == "off":
            out.append(f'<tr class="k-off" style="--ink:{ink}"><td>{esc(r["label"])}</td><td class="concept">{sym("off")}{esc(r["n"])}</td>'
                       f'<td colspan="3"><em>{esc(r["topic"])}</em></td><td>{links(r["due"])}</td></tr>')
            continue
        if k == "final":
            out.append(f'<tr class="unit"><td colspan="6">Finals</td></tr>'
                       f'<tr class="k-final"><td>{day_label(r["date"]) if r["date"] else "TBD"}</td><td class="concept">{sym("final")}</td><td><b>{esc(r["topic"])}</b>'
                       f'<span class="row-links muted">{esc(r["note"])}</span></td><td></td><td></td><td></td></tr>')
            continue
        topic = f'<b>{esc(r["topic"])}</b>'
        extra = []
        if r["link"].removesuffix(".html") in PROJECTS:
            extra.append('<span class="must-attend">In-class project: do not miss this class</span>')
        if r["slides"]:
            extra.append(f'<a class="slides-link" data-date="{r["date"]}" href="{esc(r["slides"])}">Slides</a>')
        if extra:
            topic += '<span class="row-links">' + "".join(extra) + '</span>'
        out.append(f'<tr class="k-{k}" style="--ink:{ink}" data-date="{r["date"]}"><td>{esc(r["label"])}</td>'
                   f'<td class="concept">{sym(k)}{esc(r["n"])}</td><td>{topic}</td>'
                   f'<td>{activity_cell(r["link"])}</td>'
                   f'<td>{links(r["before"])}</td><td>{links(r["due"])}</td></tr>')
    out.append("</tbody></table></div>")
    (GEN / "schedule.md").write_text(raw("\n".join(out)), encoding="utf-8")

    # ---- Podcast list -----------------------------------------------------
    # Episodes are grouped by the class they come before. Student episodes
    # are numbered in the same sequence and credit their host.
    group_topic = {}
    for r in rows:
        for it in r["before"]:
            if "eps" in it:
                group_topic[it["eps"][0]] = (r["label"], re.sub(r" \(part \d\).*$", "", r["topic"]))

    def ep_card(e, last_n):
        student = bool(e["host"])
        anchor = f'ep-{e["n"]}'
        num = esc(e["n"])
        kicker = f'Episode {esc(e["n"])}' + (f' · student episode by {esc(e["host"])}' if student else "")
        kicker_plain = f'Episode {esc(e["n"])}'
        links = [l.split("|", 1) for l in (e["links"] or "").split(" ;; ") if "|" in l]
        notes = ""
        if links:
            notes = ('<details class="ep-notes"><summary>Maps in this episode</summary><ul>'
                     + "".join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(a)}</a></li>' for a, u in links)
                     + "</ul></details>")
        return (f'<article class="ep-card{" student" if student else ""}" id="{anchor}">'
                f'<div class="ep-num" aria-hidden="true">{num}</div><div class="ep-body">'
                f'<div class="ep-kicker">{kicker}</div><h3>{esc(e["title"])}</h3>'
                + (f'<p>{esc(e["description"])}</p>' if e["description"] else "")
                + f'<audio controls preload="none" src="{esc(e["audio"])}" aria-label="Play {kicker_plain}: {esc(e["title"])}"></audio>{notes}</div></article>')

    out = ['<div class="episodes" data-quarto-disable-processing="true">']
    open_group = False
    for e in episodes:
        if e["n"] and int(e["n"]) in group_topic:
            if open_group:
                out.append("</section>")
            label, topic = group_topic[int(e["n"])]
            out.append(f'<section class="ep-group"><h2 class="ep-group-head"><span>Before {esc(label)}</span>'
                       f'{esc(topic)}</h2>')
            open_group = True
        out.append(ep_card(e, None))
    if open_group:
        out.append("</section>")
    out.append("</div>")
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
        page = ROOT / href.replace(".html", ".qmd")
        m = re.search(r'^title:\s*"(.+)"', page.read_text(encoding="utf-8"), re.M) if page.exists() else None
        title = m.group(1) if m else re.sub(r"^Activity: |, day \d$", "", rs[0]["topic"])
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
    # Pages on course/drafts.txt are not approved yet. site.js tags them
    # "Draft" in the menu and puts a banner on the page itself.
    drafts_file = COURSE / "drafts.txt"
    drafts = []
    if drafts_file.exists():
        drafts = [l.strip() for l in drafts_file.read_text(encoding="utf-8").splitlines()
                  if l.strip() and not l.startswith("#")]
    # Each activity page takes the ink of the part of the course it belongs to.
    # Each activity page gets the next ink in the list, in schedule order, so
    # pages next to each other in the schedule never share a color.
    page_ink = {}
    for r in rows:
        if r["link"] and r["link"] not in page_ink:
            page_ink[r["link"]] = BAND_COLORS[len(page_ink) % len(BAND_COLORS)]
    # The menu pages each get their own ink, so no two of them match.
    menu = ["index.html", "podcast.html", "course_information.html", "assignments.html",
            "activities.html", "final_project.html"]
    for i, name in enumerate(menu):
        page_ink[name] = BAND_COLORS[(i * 3 + 1) % len(BAND_COLORS)]
    data = {"rows": rows, "background": svg, "bandColors": BAND_COLORS, "drafts": drafts,
            "units": units, "pageInk": page_ink}
    (ROOT / "assets" / "course.js").write_text(
        "window.COURSE = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"build_course: {sum(1 for r in rows if r['n'])} meetings, {len(episodes)} episodes, {len(slides)} slide decks")


if __name__ == "__main__":
    main()
    import build_rubrics
    build_rubrics.main()
