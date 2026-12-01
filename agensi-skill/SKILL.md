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
because consistency is what the reader is paying for: the same resume must
not score differently depending on who asked.

## When to use this skill

- "Am I ready to apply for this role?"
- "What should I learn next to get a backend / data / design / finance job?"
- "Compare my CV against this job advert."
- "Build me a study plan for the next three months."
- "Which of these companies am I closest to qualifying for?"

Not for rewriting or formatting a resume. This reads one; it does not produce
one.

## Running it

Invoke the script with whichever Python 3.8+ interpreter you already use, and
the full path to the script inside this skill. `python scripts/adjudicate.py`
only works if your working directory happens to be the skill root, which it
usually is not.

Three read-only commands tell you what it already knows. Run them before you
guess:

```bash
python <skill>/scripts/adjudicate.py --profiles       # built-in role targets
python <skill>/scripts/adjudicate.py --implications   # the relationships it knows
python <skill>/scripts/adjudicate.py --help
```

Everything else reads one JSON object on stdin. **The default output is
JSON**; pass `--format markdown` when you want something to show a person.

---

## Step 1 - read the resume

Read the whole document before classifying anything. Work out what the person
actually does, not just which words appear.

## Step 2 - settle the requirements

**If the user gave you an advert, use it.** Send one requirement per skill the
advert asks for, in the order it lists them. Take the skill out of the
wording: "Hands-on experience with Docker" is a requirement for Docker. The
script strips common advert scaffolding itself, but a clean name is better
than relying on that. Split compound lines: "REST APIs / RESTful services" is
one requirement, written once.

**If they named a role instead**, you can pass `target` and omit
`requirements` entirely; the script fills them in from its built-in profiles.
`--profiles` lists them. Do not retype a profile by hand.

```json
{"target": "backend engineer", "skills": [...]}
```

**If neither exists**, write a reasonable requirement list yourself and say in
your reply that you did.

## Step 3 - classify every skill the requirements care about

Send the skills that bear on the requirements, plus any strong skill worth
showing the reader. You do not need to list every noun in the document.

Each skill needs a `status`. **It is required on every object** - the script
rejects an object without one, because silently treating it as held would
defeat the whole point.

| status | use when |
| --- | --- |
| `held` | The resume shows the person can do this |
| `learning` | They are studying it, plan to, or want to learn it |
| `denied` | They explicitly say they lack it: "no experience with Kubernetes" |
| `third_party` | It belongs to someone else: "worked alongside the Java team" |
| `unclear` | You cannot tell whether it is theirs at all |

Only `held` can satisfy a requirement. Everything else comes back to the
reader with its reason, so nothing disappears silently.

### Choosing between the close calls

**A skills list with nothing behind it is `held`, not `unclear`.** Naming a
skill is a claim, and the resume is the person's own document. Record it as
`held` with `proficiency: "listed"`. Reserve `unclear` for when you cannot
tell whose skill it is or whether it is a skill at all.

**A scoped denial is still `held`.** "No production experience with Docker"
denies the production bar while admitting the skill. Send it `held` with
`proficiency: "beginner"` and put the limit in `evidence`. Use `denied` only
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
not evidence of Data Structures unless the resume says so. Record what the
document shows, not what the course probably covered.

**Watch ordinary words.** "CV updated on request" is not computer vision.
"2 ml buffer" is not machine learning. "the R&D team" is not the R language.
"2021 - present" is not presentation skills. The C in "M.C.A." is not C.

### Proficiency and evidence

Give a `proficiency` where the resume supports one, and an `evidence` string
quoting the line you took it from. Evidence is what lets the reader check you.

- `listed` - named in a skills list and nowhere else
- `beginner` - coursework, a tutorial, "familiar with", a scoped denial
- `intermediate` - built, wrote, shipped, maintained
- `advanced` - designed, scaled, owned, migrated
- `expert` - architected, led, maintainer of

The verbs are a guide, not a rule. Weigh seniority and duration too: six years
in a role reads higher than the strongest verb in one bullet, and one bullet
saying "led" in a three-month internship reads lower. Proficiency does not
affect the score; it tells the reader how solid each match is.

## Step 4 - supply any relationship the script is missing

Run `--implications` to see what it already knows. For anything it does not,
pass the relationship rather than flattening the resume's own wording.
`implications` is a **top-level key**, beside `target` and `skills`, and it
means "holding the key demonstrates the values":

```json
{
  "target": "Structural Engineer",
  "requirements": ["BIM", "CAD", "Project management"],
  "skills": [
    {"name": "Revit", "status": "held", "proficiency": "advanced",
     "evidence": "Produced BIM models in Revit for three commercial towers"},
    {"name": "Primavera P6", "status": "held", "proficiency": "intermediate",
     "evidence": "Maintained the project schedule in Primavera P6"}
  ],
  "implications": {
    "revit": ["bim", "cad"],
    "primavera p6": ["project management"]
  }
}
```

Case does not matter. Keep them conservative: only a relationship a reasonable
interviewer would accept as evidence. They are one-directional by design -
Revit demonstrates BIM; BIM demonstrates nothing about Revit.

**This step is not optional for anything outside mainstream software.** The
seed knows common technology relationships and little else. Skip it on a
structural engineering or accountancy resume and you will report gaps the
candidate has already filled.

## Step 5 - record what you ruled out

If you considered a string and decided it was not a skill, say so in
`considered_and_rejected`. Otherwise your careful reading is invisible, and
the report looks identical to one from an agent that missed every trap.

```json
"considered_and_rejected": [
  {"text": "2 ml EDTA", "why": "millilitres, not machine learning"},
  {"text": "the R&D team", "why": "not the R language"}
]
```

## Step 6 - adjudicate

Send the whole object on stdin:

```bash
python <skill>/scripts/adjudicate.py --format markdown <<'JSON'
{
  "target": "Backend Engineer",
  "skills": [
    {"name": "Python", "status": "held", "proficiency": "advanced",
     "evidence": "Built and scaled the reporting services"},
    {"name": "PostgreSQL", "status": "held", "proficiency": "intermediate",
     "evidence": "Ran the reporting database for two years"},
    {"name": "Docker", "status": "learning",
     "evidence": "Says currently learning Docker"}
  ],
  "considered_and_rejected": []
}
JSON
```

## Step 7 - present it

Show the report, then add what only you can.

Say which gaps are quick wins and which are months of work; the week estimates
are in the roadmap and a reader cannot see that ordering at a glance. Point
out any gap marked `already started`, because that is the one they are closest
to closing. Name anything in `considered_and_rejected` that the reader might
have expected to count.

On readiness, the percentage is a starting point and not a verdict:

- below ~40%, the target is usually a few months away
- 40-70%, often a plausible applicant who should close the top gap and apply
  anyway, since requirement lists are wishes rather than filters
- above ~70%, apply now and study during the hiring process

**Override the bands when the resume warrants it, and say why.** The score
measures how completely a document evidences the requirements, so a thin
resume from an experienced person scores low and needs rewriting, not
studying. Someone already studying most of their gaps is closer than the
number suggests. A high score off three bare keywords is not readiness.

## What the script guarantees

These hold regardless of how the question was phrased, which is the point of
having a script at all:

1. Only a `held` skill can satisfy a requirement.
2. A general skill never satisfies a more specific one. React does not cover
   React Native; SQL does not cover SQL Server.
3. Implication runs one way only.
4. Scoring, ordering and tie-breaks are deterministic. The same JSON always
   produces the same report, byte for byte.
5. A requirement written as "Machine Learning (ML)" or "3+ years of SQL"
   resolves to the skill it names, and duplicates collapse so nothing is
   counted twice.
6. A gap with no curated study plan is reported as having none, rather than
   being given an invented estimate.

## What comes back

- `gap` - requirements total, matched, `matched_via`, missing, match percentage
- `roadmap` - gaps ordered by employer demand, each with a week estimate, why
  it matters, free resources, a practice task where the curated set knows the
  skill, and `already_started` when the resume says they are learning it
- `skills_counted` - what was accepted, with proficiency and evidence
- `skills_excluded` - what was not, and why
- `considered_and_rejected` - what you ruled out, echoed back

`matched_via` names the skill that satisfied a requirement indirectly, so an
indirect match never has to be taken on trust.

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
