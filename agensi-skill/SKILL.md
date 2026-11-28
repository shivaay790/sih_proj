---
name: Resume skill gap analyzer
description: Compares a resume against a target role or company's requirements and returns the skills already matched, the gaps remaining, and a prioritised learning roadmap with free resources and a practice task for each gap. Runs offline, deterministically, with no API key and no account.
---

# Resume skill gap analyzer

Turns a resume and a target role into an honest answer to one question: **what is missing, and in what order should it be learned?**

The analysis is deterministic. The same resume and the same target always produce the same report, so a candidate can re-run it after a month of study and see exactly what moved.

## When to use this skill

Use it when someone asks any of these:

- "Am I ready to apply for this role?"
- "What should I learn next to get a backend / data / ML internship?"
- "Compare my CV against this job's requirements."
- "Build me a study plan for the next three months."
- "Which of these companies am I closest to qualifying for?"

Do not use it to rewrite or format a resume. It reads a resume; it does not produce one.

## Quickstart

The resume must be plain text. If you have a PDF or DOCX, extract its text first with whatever tool you already have, then pass the text.

```bash
python scripts/analyze_resume.py --resume resume.txt --role "backend engineer" --format markdown
```

Pipe text in instead of passing a file:

```bash
cat resume.txt | python scripts/analyze_resume.py --role "data scientist"
```

Compare against requirements copied straight from a job advert:

```bash
python scripts/analyze_resume.py --resume resume.txt \
  --requirements "Python,Django,PostgreSQL,Docker,AWS" \
  --requirements-label "Acme backend internship" \
  --format markdown
```

`--format json` is the default and is the right choice when you intend to post-process the result. `--format markdown` produces a report that can be shown to a person as-is.

## Choosing a target

Pass either `--role` or `--requirements`. If both are given, `--requirements` wins.

`--role` accepts any key from `reference/roles.json`. Twelve are generic role archetypes:

`backend engineer`, `frontend engineer`, `full stack engineer`, `data analyst`, `data scientist`, `machine learning engineer`, `devops engineer`, `mobile engineer`, `qa engineer`, `cloud engineer`, `cybersecurity analyst`, `embedded engineer`

Nine more are company internship profiles drawn from published Indian listings: `asian paints`, `dell technologies`, `gail`, `hdfc bank`, `nokia`, `wipro`, `google india`, `microsoft india`, `shirke construction`. Treat these as representative starting points rather than official postings, and prefer `--requirements` when you have the actual advert text.

An unknown role key produces an error listing every valid key, so when the user names a role you do not recognise, run it once and read the list back.

To compare one resume against several targets, run the script once per target and present the match percentages together. The candidate usually wants to know which target is closest, not just whether one is reachable.

## What comes back

The JSON report has four parts:

- `target` — the human-readable name of what was compared against.
- `gap` — `requirements_total`, `matched`, `missing`, and `match_percentage`.
- `roadmap` — the missing skills ordered by how often employers ask for them, each with an estimated number of weeks, a reason it matters, free resources, and a concrete practice task.
- `detected_skills` — every known skill found in the resume, with a mention count and an inferred proficiency of beginner, intermediate, advanced or expert.

Ordering matters: the roadmap is sorted by demand, not by the order the requirements happened to appear. A candidate missing both Kubernetes and SQL is told to learn SQL first.

## How matching works, and why it is strict

Skills are matched on whole words, never substrings. This is deliberate:

- `Java` does not match `JavaScript`
- `R` does not match `React`
- `C` does not match `C++`
- `SQL` inside `PostgreSQL` is not counted as a separate SQL mention

Substring matching inflates a candidate's apparent match percentage and produces study plans that skip things they genuinely cannot do. Multi-word skills still match as contiguous phrases, so `machine learning` matches `machine learning engineer`.

Common abbreviations are expanded before comparison, so `ML`, `NLP`, `K8s`, `OOPS` and `JS` are understood. The full table is in `reference/skills.json` under `aliases`.

## Interpreting the result for the user

A match percentage on its own is not advice. When presenting the report:

- Below roughly 40%, the honest framing is that this target is a few months away, and the roadmap is the path rather than a checklist to rush.
- Between 40% and 70%, the candidate is a plausible applicant who should close the top one or two gaps and apply anyway, since requirement lists are usually wishes rather than filters.
- Above 70%, tell them to apply now and treat the remaining gaps as study during the hiring process.

Say which gaps are quick wins. `Git` and `Bash` take a week each; `Data Structures` and `Deep Learning` take two months. A candidate reading a flat list cannot see that difference, and the `estimated_weeks` field exists so you can point it out.

## Optional: richer output with a language model

The script itself makes no network calls and reads no environment variables, so it works with no credentials of any kind.

If you as the agent already have model access, you can add value on top of the report by writing a tailored summary paragraph, rephrasing the roadmap for the candidate's experience level, or drafting bullet points that evidence the matched skills. Do that from the script's JSON output. The script does not need and will not use an API key.

## Files in this skill

| Path | Purpose |
| --- | --- |
| `scripts/analyze_resume.py` | Everything. Python 3.8+, standard library only, no third-party packages, no sibling files. |

The script is deliberately self-contained: it is run alone from a temporary file, so it cannot read anything shipped beside it. All three datasets are embedded in it as plain dictionaries near the top:

- `SKILLS` — 186 technical skills plus soft skills, languages, and the alias table that expands `ML`, `OOPS`, `K8s`, `JS` and friends.
- `ROLES` — 21 target requirement sets.
- `LEARNING_RESOURCES` — free resources, week estimates, the demand ranking that orders the roadmap, and a practice task per skill.

To add a role or a skill, edit the matching dictionary directly. No other file needs to change.

## Limitations worth stating up front

- `detected_skills` only lists the 203 skills in `reference/skills.json`, so a niche technology will be absent from that section even when the resume mentions it. Gap analysis is not limited this way: a requirement also counts as met when its own wording appears in the resume, so targets can name things the taxonomy has never heard of. Add a skill to the taxonomy if you want it to appear in `detected_skills` with a proficiency.
- Proficiency is inferred from wording near each mention and is a rough signal, not an assessment.
- It reads plain text only. PDF and DOCX must be converted first.
- Company requirement sets are illustrative. Real adverts change; prefer `--requirements` with the live text.
- It measures stated skills against stated requirements. It cannot judge whether the candidate can actually do the work, and should not be presented to the user as if it could.
