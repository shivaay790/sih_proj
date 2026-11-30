---
name: Resume skill gap analyzer
description: Compares a resume against any target role and returns the requirements already met, the gaps remaining, and a prioritised learning roadmap. You read the resume; a bundled script adjudicates what you found under fixed rules, so the verdict is consistent rather than improvised. Works for any field, not a fixed list of technologies.
---

# Resume skill gap analyzer

Turns a resume and a target into an honest answer to one question: **what is
missing, and in what order should it be learned?**

The work is split. You read the resume and decide what it demonstrates,
because that needs judgement and works in any field, any language and any
layout. The bundled script then judges what you found against fixed rules,
because consistency is what a reader is actually paying for: the same
analysis must not come out differently depending on how the question was
phrased.

## When to use this skill

- "Am I ready to apply for this role?"
- "What should I learn next to get a backend / data / design / finance job?"
- "Compare my CV against this job advert."
- "Build me a study plan for the next three months."
- "Which of these companies am I closest to qualifying for?"

Not for rewriting or formatting a resume. This reads one; it does not produce
one.

## How to run it

### Step 1 - read the resume

Read the whole document first. Work out what the person actually does, not
just which words appear.

### Step 2 - list the target's requirements

Prefer the real advert if the user supplied one: take its requirements
verbatim, in the order it lists them. Otherwise use one of the built-in
profiles, which you can list with:

```bash
python scripts/adjudicate.py --profiles
```

If neither exists, derive a reasonable requirement list for the role yourself
and say in your reply that you did.

### Step 3 - classify every relevant skill

For each skill the resume touches, decide one `status`. This is the most
important judgement you make, and it is why the result can be trusted:

| status | use when |
| --- | --- |
| `held` | The resume shows the person can do this |
| `learning` | They say they are studying it, plan to, or are interested in learning it |
| `denied` | They explicitly say they lack it: "no experience with Kubernetes" |
| `third_party` | It belongs to someone else: "worked alongside the Java team" |
| `unclear` | Named with nothing behind it and you genuinely cannot tell |

Only `held` can satisfy a requirement. Everything else is reported back to
the reader with the reason, so nothing disappears silently.

Judgement notes that matter, learned from real resumes:

- **A job title is the candidate's own.** "Worked as a Python developer" is
  `held`. "Worked alongside the Java team" is `third_party`.
- **An objective is not an intention.** "Interested in infrastructure roles
  applying Linux and bash" describes what they already do. "Interested in
  Kubernetes" is `learning`.
- **Watch ordinary words.** "CV updated on request" is not computer vision.
  "2 ml buffer" is not machine learning. "the R&D team" is not the R
  language. "2021 - present" is not presentation skills. The C in "M.C.A." is
  not the C language.
- **A heading governs its section.** Everything under "CURRENTLY LEARNING" is
  `learning`, whatever the rows say.
- **Prefer the specific name.** If the resume says PostgreSQL, send
  PostgreSQL, not SQL. The script knows PostgreSQL demonstrates SQL and will
  say so in the report. Sending SQL throws that evidence away.

Give each skill a `proficiency` where the resume supports one, and an
`evidence` string quoting or paraphrasing the line you took it from. Evidence
is what lets the reader check you.

- `listed` - named in a skills list with nothing behind it anywhere
- `beginner` - coursework, a tutorial, "familiar with"
- `intermediate` - built, wrote, shipped, maintained
- `advanced` - designed, scaled, owned, migrated
- `expert` - architected, led, maintainer of

`listed` is the useful one. A wall of `listed` skills is usually the most
informative thing in a report, so do not inflate it.

### Step 4 - adjudicate

Send what you found as JSON on stdin:

```bash
python scripts/adjudicate.py --format markdown <<'JSON'
{
  "target": "Backend Engineer",
  "requirements": ["Python", "SQL", "Docker", "Git", "Kubernetes"],
  "skills": [
    {"name": "Python", "status": "held", "proficiency": "advanced",
     "evidence": "Built and scaled the reporting services"},
    {"name": "PostgreSQL", "status": "held", "proficiency": "intermediate",
     "evidence": "Ran the reporting database for two years"},
    {"name": "Git", "status": "held", "proficiency": "listed",
     "evidence": "Named in the skills list"},
    {"name": "Docker", "status": "learning",
     "evidence": "Says currently learning Docker"},
    {"name": "Kubernetes", "status": "denied",
     "evidence": "Says no experience with Kubernetes"}
  ]
}
JSON
```

Use `--format json` instead when you want to post-process the result.

### Step 5 - present it

Show the report. Then add what only you can: which gaps are quick wins, which
matter most for this particular person, and whether they should apply now
anyway. A match percentage on its own is not advice.

Useful framing:

- below ~40%, the target is a few months away and the roadmap is the path
- 40-70%, they are a plausible applicant who should close the top gap and
  apply anyway, because requirement lists are wishes rather than filters
- above ~70%, apply now and study during the hiring process

## Extending it for the domain in front of you

The script ships a curated starting set, not a closed world. Any skill or
requirement name is accepted whether or not it has heard of it.

When a relationship matters for this resume and the script would not know it,
pass it in. `implications` means "holding the key demonstrates the values":

```json
"implications": {
  "snowflake": ["sql", "data warehousing"],
  "xero": ["bookkeeping"],
  "revit": ["bim", "cad"]
}
```

Keep these conservative: only a relationship a reasonable interviewer would
accept as evidence. They are one-directional by design. Snowflake
demonstrates SQL; SQL demonstrates nothing about Snowflake.

## What the script guarantees

These hold no matter how the question was phrased, which is the point of
having a script at all:

1. Only a `held` skill can satisfy a requirement.
2. A general skill never satisfies a more specific one. React does not cover
   React Native; SQL does not cover SQL Server.
3. Implication runs one way only.
4. Scoring, ordering and tie-breaks are deterministic. The same JSON always
   produces the same report, byte for byte.
5. Duplicate requirements collapse, so an advert written "Machine Learning
   (ML)" is not counted twice.
6. A gap with no curated study plan is reported as having none, rather than
   being given an invented estimate.

## What comes back

- `gap` - requirements total, matched, `matched_via`, missing, match percentage
- `roadmap` - gaps ordered by employer demand, each with a week estimate, why
  it matters, free resources and a practice task, where the curated set knows
  the skill
- `skills_counted` - what was accepted, with proficiency and evidence
- `skills_excluded` - what was not, and why

`matched_via` is worth surfacing: it names the skill that satisfied a
requirement indirectly, so an indirect match never has to be taken on trust.

## Where it stops

- The judgement is yours. The script enforces consistency; it cannot tell
  whether you read the resume correctly. Quote evidence so the reader can
  check.
- Proficiency is a rough signal, not an assessment.
- The curated roadmap covers common technical skills. Outside that it will
  correctly say it has no study plan, and the useful next step is for you to
  suggest one.
- Built-in company profiles are illustrative starting points, not official
  postings. Prefer the live advert.
- This compares stated skills against stated requirements. It cannot tell
  anyone whether a candidate can do the job, and must not be presented as
  though it can.

## Files

| Path | Purpose |
| --- | --- |
| `scripts/adjudicate.py` | The adjudicator. Python 3.8+, standard library only, no network, no API key |

The curated aliases, implication graph, role profiles and learning resources
are embedded in that one file, because a script runs on its own and cannot
read anything shipped beside it.
