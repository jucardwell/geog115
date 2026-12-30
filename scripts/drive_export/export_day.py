#!/usr/bin/env python3
"""Build Word copies of one class day's materials for Julia's Drive folder.

    python3 scripts/drive_export/export_day.py 2027-01-06 --ref origin/main --out /home/user/drive_out

Exports what course/schedule.csv lists for that date: the in-class activity page (link column) and
the assignments due that day (due column, looked up in course/assignments.csv). Writes
<out>/<date>/manifest.json (title, folder id, file ref, hash). On a no-class day the manifest is empty.
--final (after the last exam): final exam, answer key, study guide, Course Information, Schedule.
Slides are never exported (they already live in Drive).
"""
import argparse, csv, datetime, hashlib, json, pathlib, re, shutil, subprocess, sys
import yaml

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
SITE = "https://jucardwell.github.io/geog115/"
# Word files of the exam. Never commit them: this repository is public.
TESTS = pathlib.Path("/mnt/project-files/GEOG115/tests")
# Where the website is edited before it is published (there is no draft branch).
WORK = "origin/claude/project-thread-o6vpgh"
FOLDER = {  # inside Teaching/Spring_2027/GEOG115/course_materials
    "homework": "1O2vtHE0wvZsNAjJAIQ7oXDx1gMjNDile",
    "activity": "1qj7M7gjliFyj3Jh8cm5f2NdlhKymwrg8",
    "test": "1969MfEXJOu_3Rl6DeW4hqCcHDgSdEG51",
    "test_key": "1A6Ash5zc1ykuXCS7Vg28RPeWrW39Dy_D",
    "course": "1gs5-Yf2pX2pQuCVN8vaVeAzGLOOhZtcI",
}
# Runs the site's own build, but with the rubrics committed on the live branch
# (build_rubrics.py would otherwise copy in the newest unpublished ones).
BUILD = ("import sys, pathlib; sys.path.insert(0, 'scripts'); import build_course, build_rubrics; "
         "build_rubrics.SHARED = pathlib.Path('/nonexistent'); build_course.main(); build_rubrics.main()")


class Stop(Exception):
    pass


class Exporter:
    def __init__(self, src, out):
        self.src, self.out, self.items = src, out, []
        self.vars = yaml.safe_load((src / "_variables.yml").read_text())
        self.sources, self.failed = set(), False
        self.drafts = {s.strip() for s in (src / "course/drafts.txt").read_text().splitlines()
                       if s.strip() and not s.startswith("#")}

    def rows(self, name):
        return list(csv.DictReader(open(self.src / f"course/{name}.csv", encoding="utf-8")))

    def attempt(self, what, fn, *args):
        """One item that fails must not keep the others from being copied."""
        try:
            fn(*args)
        except (Stop, OSError, KeyError, subprocess.CalledProcessError) as e:
            self.failed = True
            print(f"STOP: {what}: {e}")

    def page(self, rel):
        """(title, body) of a page."""
        self.sources.add(rel)
        raw = (self.src / rel).read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", raw, re.S)
        title = str(yaml.safe_load(m.group(1)).get("title", "")) if m else ""
        body = raw[m.end():] if m else raw
        if re.search(r"^```\{(r|python)", raw, re.M):
            raise Stop(f"{rel} runs code, which this script does not export")
        return title, body

    def clean(self, body):
        body = re.sub(r"\{\{< include (\S+) >\}\}", lambda m: self.page(m.group(1))[1], body)
        body = re.sub(r"\{\{< var (\w+) >\}\}", lambda m: str(self.vars[m.group(1)]), body)
        left = re.findall(r"\{\{<.*?>\}\}", body)
        if left:
            raise Stop(f"unhandled shortcodes {left[:3]}")
        body = re.sub(r"\]\((?!http|#|mailto)([\w-]+)\.(?:qmd|html)(#[\w-]+)?\)",
                      lambda m: f"]({SITE}{m[1]}.html{m[2] or ''})", body)
        body = re.sub(r"```\{=html\}\n(.*?)\n```", self.tidy_html, body, flags=re.S)
        return re.sub(r'(\{[^}\n]*?)\bfig-alt=', r"\1alt=", body)

    def tidy_html(self, m):
        """Tables (rubrics, grades, schedule) are HTML; pages.lua makes them Word tables. The site puts
        some pieces on their own line with CSS, so put real line breaks there."""
        h = re.sub(r"<svg.*?</svg>", "", m.group(0), flags=re.S)
        h = re.sub(r'(</b>|</span>)(<span class="(?:rubric-pts|muted|row-links|must-attend)[^>]*>)', r"\1<br>\2", h)
        h = re.sub(r'(<td><span class="rubric-pts">[^<]*</span>)', r"\1<br>", h)
        h = re.sub(r'</span><a class="slides-link"', '</span><br><a class="slides-link"', h)
        h = re.sub(r'(<span class="unit-no">Week</span>)', r"\1 ", h)
        h = re.sub(r'(<tr class="part"[^>]*><td[^>]*><span>[^<]*</span>)', r"\1: ", h)
        return re.sub(r'href="(?!http|#|mailto)([^"]+)"', lambda k: f'href="{SITE}{k[1]}"', h)

    def add(self, kind, title, path, digest, match=None):
        ref = hashlib.sha256(path.read_bytes()).hexdigest()
        self.items.append({"kind": kind, "title": title, "folder": FOLDER[kind], "source_hash": digest,
                           "match": match or title, "base64Content": f"sha256:{ref}:{path}"})

    def build(self, kind, title, heading, body, match=None):
        md = f"# {heading}\n\n{body}"
        safe = re.sub(r"[^\w -]", "", title)
        mdp, out = self.out / f"{safe}.md", self.out / f"{safe}.docx"
        mdp.write_text(md, encoding="utf-8")
        tree = json.loads(subprocess.run(["pandoc", str(mdp), "-f", "markdown", "--lua-filter", str(HERE / "pages.lua"),
                                          "-t", "json"], capture_output=True, text=True, check=True).stdout)
        alts, imgs = [], []

        def walk(x):
            if isinstance(x, dict):
                if x.get("t") == "Image":
                    kv = dict(x["c"][0][2])
                    alts.append(kv.get("alt") or text(x["c"][1]))
                    imgs.append(x["c"][2][0])
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)

        def text(x):
            if isinstance(x, dict):
                return x["c"] if x.get("t") == "Str" else " " if x.get("t") in ("Space", "SoftBreak") else text(x.get("c", []))
            return "".join(text(v) for v in x) if isinstance(x, list) else ""
        walk(tree["blocks"])
        run = subprocess.run(["pandoc", "-f", "json", "-o", str(out), f"--reference-doc={HERE/'reference.docx'}",
                              "--resource-path", str(self.src), "-M", "lang=en-US", "-M", f"title-meta={heading}"],
                             input=json.dumps(tree), capture_output=True, text=True, check=True)
        if run.stderr.strip():
            raise Stop(run.stderr.strip())
        if any(not a.strip() for a in alts):
            print(f"WARNING: {title}: {sum(not a.strip() for a in alts)} figure(s) without alt text")
        ap = self.out / f"{safe}.alts.json"
        ap.write_text(json.dumps(alts))
        r = subprocess.run([sys.executable, str(HERE / "fixalt.py"), str(out), str(ap)], capture_output=True, text=True, check=True)
        if r.stdout.strip():
            raise Stop(r.stdout.strip())
        h = hashlib.sha256(json.dumps(tree["blocks"]).encode())
        for i in imgs:
            p = self.src / i
            if p.exists():
                h.update(p.read_bytes())
        self.add(kind, title, out, h.hexdigest()[:32], match)

    def activity(self, slug, date):
        title, body = self.page(f"{slug}.qmd")
        self.build("activity", f"{date} {title}", title, self.clean(body), match=title)

    def homework(self, slug):
        title, body = self.page(f"{slug}.qmd")
        self.build("homework", title, title, self.clean(body))

    def test_doc(self, kind, title, stem):
        src, out = TESTS / f"{stem}.docx", self.out / f"{title}.docx"
        if not src.exists():
            raise Stop(f"{src} is not there")
        shutil.copyfile(src, out)
        self.add(kind, title, out, hashlib.sha256(src.read_bytes()).hexdigest()[:32])

    def day(self, date):
        every = self.rows("schedule")
        rows = [r for r in every if r["date"] == date and r["kind"] in ("class", "activity", "project")]
        slugs = {a["due"]: a["slug"] for a in self.rows("assignments")}
        for r in rows:
            link = r["link"].strip()
            # The final project page is an assignment, even on days it is linked as the activity.
            work = ["final_project"] if link == "final_project" else []
            if link and not work:
                first = min(x["date"] for x in every if x["link"].strip() == link)  # two-day projects
                self.attempt(link, self.activity, link, first)
            for d in filter(None, (s.strip() for s in r["due"].split(";"))):
                if d not in slugs:
                    self.failed = True
                    print(f'STOP: "{d}" is due but is not in course/assignments.csv')
                elif slugs[d]:
                    work.append(slugs[d])
            for slug in dict.fromkeys(work):
                self.attempt(slug, self.homework, slug)
        return rows

    def final(self):
        for kind, title, stem in (("test", "Final Exam", "final_exam"),
                                  ("test_key", "Final Exam Answer Key", "final_exam_answer_key"),
                                  ("test", "Final Exam Study Guide", "final_exam_study_guide")):
            self.attempt(title, self.test_doc, kind, title, stem)
        self.attempt("Course Information", lambda: self.build(
            "course", "Course Information", "Course Information", self.clean(self.page("course_information.qmd")[1])))
        self.attempt("Schedule", lambda: self.build(
            "course", "Schedule", "Schedule", self.clean(self.page("_generated/schedule.md")[1])))


def unpublished(git, ref, sources):
    """Pages changed on the website's working branch since it left the live one, and still different."""
    if subprocess.run(git + ["rev-parse", "-q", "--verify", WORK], capture_output=True).returncode:
        return []
    names = [set(subprocess.run(git + ["diff", "--name-only", spec, "--", *sorted(sources)],
                                capture_output=True, text=True, check=True).stdout.split())
             for spec in (f"{ref}...{WORK}", f"{ref}..{WORK}")]
    return sorted(names[0] & names[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("date", nargs="?")
    ap.add_argument("--ref", default="origin/main")
    ap.add_argument("--out", default="/home/user/drive_out")
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args()
    if a.final == bool(a.date):
        ap.error("give a date or --final")
    if a.date:
        datetime.date.fromisoformat(a.date)
    out = pathlib.Path(a.out).resolve() / (a.date or "final")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    src = out / "_src"
    git = ["git", "-C", str(REPO)]
    subprocess.run(git + ["worktree", "prune"], check=True)
    subprocess.run(git + ["worktree", "add", "-q", "--detach", "--no-checkout", str(src), a.ref], check=True)
    try:
        # everything but the podcast audio, which is large and never exported
        subprocess.run(["git", "-C", str(src), "checkout", "-q", "HEAD", "--", ".", ":(exclude)audio"], check=True)
        subprocess.run([sys.executable, "-c", BUILD], cwd=src, check=True, stdout=subprocess.DEVNULL)
        x = Exporter(src, out)
        if a.final:
            x.final()
        elif not x.day(a.date):
            print("No class that day: nothing to export.")
        elif not x.items and not x.failed:
            print("Class meets, but no activity page or assignment is listed: nothing to export.")
        pages = {s for s in x.sources if not s.startswith("_generated/")}
        draft = sorted(p for p in pages if pathlib.Path(p).stem in x.drafts)
        if draft:
            print("NOTE: still marked Draft on the live site:", ", ".join(draft))
        diff = unpublished(git, a.ref, pages) if pages else []
        if diff:
            print("NOTE: unpublished changes on the website's working branch:", ", ".join(diff))
        (out / "manifest.json").write_text(json.dumps(x.items, indent=1))
        for i in x.items:
            print(f"{i['kind']:13} {i['title']}")
    finally:
        subprocess.run(git + ["worktree", "remove", "--force", str(src)], check=False)
    sys.exit(1 if x.failed else 0)


main()
