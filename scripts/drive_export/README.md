# Class day Drive copies (not part of the site)

After each class day, copies that day's materials to Julia's Drive folder
Teaching > Spring_2027 > GEOG115 > course_materials as Google Docs. Adapted from
jucardwell/geog391. Lives only on branch `claude/project-thread-1xod2c`; never merge it into main.

1. `git fetch origin` (all branches), check out the branch, then
   `python3 scripts/drive_export/export_day.py YYYY-MM-DD` (reads `origin/main`, the live site).
   `--final` instead of a date: final exam, answer key, study guide, Course Information, Schedule.
   Needs pandoc and pyyaml.
2. It prints STOP for anything it can't export cleanly (the other items are still built, and it exits
   with an error) and NOTE for pages marked Draft on the live site (course/drafts.txt) or changed on
   the website's working branch but not yet live.
3. For each item in `<out>/<date>/manifest.json`, list Google Docs in `folder` whose title is
   `match` (activities: ignore the date in front). If one carries appProperty `source_hash` equal
   to the item's, skip it. Otherwise create_file (contentMimeType Word, base64Content from the
   manifest, addAppProperties source_hash), confirm it exists, then trash the older copy.
   Search results can include files already in the trash and come in several pages: skip the trashed
   ones and read every page.
   Never trash anything else: no slides, no PDFs, nothing Julia added. If unsure, leave it.
4. Exam files are Word files in the project folder GEOG115/tests: final_exam.docx,
   final_exam_answer_key.docx, final_exam_study_guide.docx. This repository is public, so never
   commit them.

What maps to what: the schedule's link column is the in-class activity; its due column is homework
(course/assignments.csv). The final project page counts as homework. A two-day project keeps the
date of its first day. This course has no readings, quizzes or tutorials.
