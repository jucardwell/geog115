"""Write the rubric tables for the course pages from course/rubrics_data.py.

course/rubrics_data.py is a copy of the file the Canvas rubrics are made from
(/mnt/project-files/GEOG115/rubrics/rubrics_data.py). When that file is
available, it is copied in first, so the site and Canvas always match.
Each page includes _generated/rubric_<key>.md.
"""
import html, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = Path("/mnt/project-files/GEOG115/rubrics/rubrics_data.py")
LOCAL = ROOT / "course" / "rubrics_data.py"
OUT = ROOT / "_generated"


def fmt(p):
    return f"{p:g}"


def table(rub):
    rows = rub["rows"]
    cols = rows[0].get("level_names") or R.LEVELS
    out = ['<div class="rubric-wrap" tabindex="0" role="region" aria-label="Rubric"><table class="rubric-table"><thead><tr><th scope="col">Criteria</th>']
    out += [f'<th scope="col">{html.escape(c)}</th>' for c in cols]
    out.append("</tr></thead><tbody>")
    for r in rows:
        pts = R.points(r)
        note = f'<span class="muted">{html.escape(r["note"])}</span>' if r.get("note") else ""
        out.append(f'<tr><th scope="row"><b>{html.escape(r["name"])}</b>'
                   f'<span class="rubric-pts">{fmt(r["points"])} points</span>{note}</th>')
        for p, text in zip(pts, r["levels"]):
            out.append(f'<td><span class="rubric-pts">{fmt(p)}</span>{html.escape(text)}</td>')
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "```{=html}\n" + "".join(out) + "\n```\n"


def main():
    if SHARED.exists():
        shutil.copyfile(SHARED, LOCAL)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(LOCAL.parent))
    global R
    import rubrics_data as R
    OUT.mkdir(exist_ok=True)
    for key, rub in R.RUBRICS.items():
        if key.endswith("_explanation"):
            continue
        ex = R.RUBRICS.get(key + "_explanation")
        if ex:
            # In-class projects: the group's work and each student's handwritten answer.
            part = "Your Map" if key == "campus_navigation_map" else "Group Work"
            md = (f"## Rubric ({fmt(R.total(key) + R.total(key + '_explanation'))} points)\n\n"
                  f"### {part} ({fmt(R.total(key))} points)\n\n" + table(rub) +
                  f"\n### Your Own Explanation ({fmt(R.total(key + '_explanation'))} points)\n\n" + table(ex))
        else:
            md = f"## Rubric ({fmt(R.total(key))} points)\n\n" + table(rub)
        (OUT / f"rubric_{key}.md").write_text(md)
    # The final project page shows its four parts together.
    parts = ["final_proposal", "final_product", "final_presentation", "peer_evaluation"]
    total = sum(R.total(k) for k in parts) + 10
    md = [f"### Rubric ({fmt(total)} points total)\n", "One member of each group should submit all material to Canvas.\n",
          "The final project has five graded parts: the proposal, the product, the presentation, "
          "attendance on the seven final project days (10 points, minus 2 for each day you miss) "
          "and the peer and self evaluation.\n"]
    for k in parts:
        rub = R.RUBRICS[k]
        md.append(f"#### {rub['title'].removesuffix(' Rubric')} ({fmt(R.total(k))} points)\n\n" + table(rub))
    (OUT / "rubric_final_project.md").write_text("\n".join(md))
    print(f"build_rubrics: {len(R.RUBRICS)} rubrics")


if __name__ == "__main__":
    main()
