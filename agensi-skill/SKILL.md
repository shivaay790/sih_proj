---
name: Resume skill gap analyzer
description: Compares a resume against any target role or job advert and returns the requirements already met, the gaps remaining, and a prioritised learning roadmap. You read the resume and judge it; a bundled script adjudicates your reading under fixed rules, so the verdict is consistent rather than improvised. Works in any field, because it carries no list of skills.
---

# Resume skill gap analyzer

Answers one question honestly: **what is missing, and in what order should it
be learned?**

You already know what Revit is, what a staff nurse does, and how long SQL
takes to learn. The script knows none of that and never will, because a
built-in list would only cover the fields somebody thought to type in. So the
split is:

- **You** read the resume, decide what it demonstrates, and supply the domain
  knowledge: the requirements, which skills prove which others, how long a gap
  takes to close.
- **The script** adjudicates. Only a demonstrated skill counts, implication
  runs one way, nothing is counted twice, ordering is deterministic, and
  anything you omit is reported as absent rather than invented.

That last part is the whole point. The same resume must not score differently
because the question was phrased differently.

## When to use this skill

- "Am I ready to apply for this role?"
- "What should I learn next to get a backend / nursing / audit / design job?"
- "Compare my CV against this job advert."
- "Build me a study plan for the next three months."

Not for rewriting or formatting a resume. This reads one; it does not write one.

## Running it

Use whichever Python 3.8+ interpreter you already have, and the full path to
the script. `python scripts/adjudicate.py` only works if your working
directory happens to be the skill root, which it usually is not.

```bash
python <skill>/scripts/adjudicate.py --schema                      # the input contract
python <skill>/scripts/adjudicate.py < reading.json                # JSON report
python <skill>/scripts/adjudicate.py --format markdown < reading.json
```

Run `--schema` if you are unsure of a key. Bad input is rejected with `ERROR:`
lines naming the problem — fix the reading and run it again.

---

## Step 1 — read the resume

Read all of it before classifying anything. Work out what the person actually
does, not which words appear.

## Step 2 — settle the requirements

**If the user gave you an advert, use it.** One requirement per skill it asks
for, in the order listed — that order becomes the roadmap order, so keep it.
Take the skill out of the wording: "Hands-on experience with Docker" is a
requirement for Docker. Split compound lines: "REST APIs / RESTful services"
is one requirement, written once.

**If they named a role instead**, write the requirement list yourself from what
that role actually demands in that industry, and say in your reply that you
did. There are no built-in role profiles; your judgement is better than a
canned list, and it works for roles no list would contain.

## Step 3 — classify every skill the requirements touch

Send the skills that bear on the requirements, plus any strong skill worth
showing the reader. You need not list every noun in the document.

Every skill needs a `status`. **The script rejects an object without one**,
because silently treating it as held would defeat the point.

| status | use when |
| --- | --- |
| `held` | The resume shows the person can do this |
| `learning` | They are studying it, plan to, or want to learn it |
| `denied` | They explicitly say they lack it |
| `third_party` | It belongs to someone else: "worked alongside the Java team" |
| `unclear` | You cannot tell whether it is theirs at all |

Only `held` can satisfy a requirement. Everything else comes back to the
reader with its reason, so nothing disappears silently.

### The footguns

These are the calls that go wrong in practice. Everything else you already
know how to judge.

**A skills list with nothing behind it is `held`, not `unclear`.** Naming a
skill is a claim, and the resume is the person's own document. Record it
`held` with `proficiency: "listed"`. Reserve `unclear` for when you cannot
tell whose skill it is, or whether it is a skill at all.

**A scoped denial is still `held`.** "No production experience with Docker"
denies the production bar while admitting the skill. Send `held`,
`proficiency: "beginner"`, and put the limit in `evidence`. Use `denied` only
for a flat denial with nothing left standing.

**A job title is the candidate's own.** "Worked as a Python developer" is
`held`. "Worked alongside the Java team" is `third_party`.

**An objective is not an intention.** "Interested in infrastructure roles
applying Linux and bash" describes what they already do. "Interested in
Kubernetes" is `learning`.

**A heading usually governs its section**, so everything under "CURRENTLY
LEARNING" is `learning`. If a dated work entry contradicts the heading, the
work entry wins.

**A degree does not demonstrate its syllabus.** A computer science degree is
not evidence of data structures unless the resume says so. Record what the
document shows, not what the course probably covered.

**Watch ordinary words.** "CV updated on request" is not computer vision.
"2 ml buffer" is not machine learning. "the R&D team" is not the R language.
"2021 - present" is not presentation skills. The C in "M.C.A." is not C.

### Proficiency and evidence

Give a `proficiency` where the resume supports one, and an `evidence` string
quoting the line you took it from. Evidence is what lets the reader check you.

`listed` · `beginner` · `intermediate` · `advanced` · `expert`

Weigh seniority and duration, not just verbs: six years in a role reads higher
than the strongest verb in one bullet, and "led" in a three-month internship
reads lower. Proficiency does not affect the score; it tells the reader how
solid each match is.

## Step 4 — declare what proves what

The script will not guess that Jenkins proves CI/CD or that Revit proves BIM.
Say so, and the report will credit the requirement and name what satisfied it.

Put it on the skill:

```json
{"name": "Revit", "status": "held", "proficiency": "advanced",
 "evidence": "Produced BIM models in Revit for three commercial towers",
 "demonstrates": ["BIM", "CAD"]}
```

Keep them conservative — only what a reasonable interviewer would accept. They
are **one-directional**: Revit demonstrates BIM; BIM demonstrates nothing about
Revit. PostgreSQL demonstrates SQL, never the reverse.

Use `aka` for other names of the same skill (`"aka": ["Postgres", "psql"]`),
not for things it merely implies.

**Do this for every resume, not just unusual ones.** Skip it and you will
report gaps the candidate has already filled.

## Step 5 — supply the study plan

For each gap, give what you know. Anything you omit is reported as missing, so
a thin roadmap is an honest one, not a broken one — but it is also a worse
answer, and you know this material.

```json
"roadmap": {
  "Kubernetes": {
    "weeks": 4,
    "why": "The orchestration layer most production container workloads run on.",
    "resources": [{"title": "Kubernetes Tutorials", "provider": "Kubernetes",
                   "url": "https://kubernetes.io/docs/tutorials/"}],
    "practice": "Run a two-service app on kind with a service and an ingress.",
    "priority": 1
  }
}
```

Order the roadmap by what actually gets this person hired in this field —
`priority` 1 first. Without it the script falls back to the order the
requirements arrived in. Prefer free, official documentation.

## Step 6 — record what you ruled out

If you considered a string and decided it was not a skill, say so. Otherwise
your careful reading is invisible and the report looks identical to one from
an agent that missed every trap.

```json
"considered_and_rejected": [{"text": "the R&D team", "why": "not the R language"}]
```

## Step 7 — answer anything it flags, then run it again

The report comes back with a `needs_review` block. **Do not show anyone a
score until that block is empty or settled.**

The script cannot tell that Jenkins demonstrates CI/CD or that Postgres and
PostgreSQL are one skill — that is your knowledge, not its. What it can do is
notice that a gap sits suspiciously close to something already held, and ask
rather than quietly reporting a gap it is unsure about:

```
## Worth a second look
- **PostgreSQL** was counted as a gap.
  - Postgres looks like another name for PostgreSQL. If it is, add
    'PostgreSQL' to that skill's "aka".
```

Each entry is a question for you. Answer it one of two ways:

- **It was a miss.** Add the `aka` or the `demonstrates` and run the script
  again. The score corrects itself.
- **It is a real gap.** Put the requirement in `reviewed` and run it again.
  The question stops being raised, so the loop ends.

A `notes` entry saying no skill declared what it demonstrates almost always
means step 4 was skipped. Go back and do it.

One correcting pass is normal. Two is fine. If a third changes nothing, stop
and present what you have, saying which gaps you were unsure about.

## Step 8 — present it

Show the report, then add what only you can.

Say which gaps are quick wins and which are months of work. Point out any gap
marked `already started`, because that is the one they are closest to closing.
Name anything in `considered_and_rejected` the reader might have expected to
count.

On readiness, the percentage is a starting point, not a verdict:

- below ~40%, the target is usually a few months away
- 40–70%, often a plausible applicant who should close the top gap and apply
  anyway, since requirement lists are wishes rather than filters
- above ~70%, apply now and study during the hiring process

**Override the bands when the resume warrants it, and say why.** The score
measures how completely a document evidences the requirements, so a thin
resume from an experienced person scores low and needs rewriting, not
studying. Someone already studying most of their gaps is closer than the
number suggests. A high score off three bare keywords is not readiness.

## What the script guarantees

1. Only a `held` skill can satisfy a requirement.
2. A general skill never satisfies a more specific one. React does not cover
   React Native; SQL does not cover SQL Server.
3. Implication runs one way only, and a circular claim cannot hang it.
4. Scoring, ordering and tie-breaks are deterministic. The same JSON always
   produces the same report, byte for byte.
5. A requirement written as "Machine Learning (ML)" or "3+ years of SQL"
   resolves to the skill it names, and duplicates collapse so nothing is
   counted twice.
6. Nothing is invented. A gap you gave no estimate for is reported as having
   none, and a gap it is unsure about is raised as a question rather than
   quietly scored either way.

## What comes back

- `gap` — totals, `matched`, `matched_via`, `missing`, match percentage
- `needs_review` — `unresolved` gaps that sit close to something held, each
  with a question, plus general `notes`. Advisory: it never moves the score
- `roadmap` — gaps in order, each with whatever you supplied, plus
  `already_started` when the resume says they are learning it
- `skills_counted` — what was accepted, with proficiency and evidence
- `skills_excluded` — what was not, and why
- `considered_and_rejected` — what you ruled out, echoed back

## Where it stops

- The judgement is yours. The script enforces consistency; it cannot tell
  whether you read the resume correctly. Quote evidence so the reader can check.
- Proficiency is a rough signal, not an assessment.
- The quality of the roadmap is the quality of what you supply.
- This compares stated skills against stated requirements. It cannot tell
  anyone whether a candidate can do the job, and must not be presented as
  though it can.

## Files

| Path | Purpose |
| --- | --- |
| `scripts/adjudicate.py` | The adjudicator. Python 3.8+, standard library only, no network, no API key |
