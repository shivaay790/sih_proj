#!/usr/bin/env python3
"""Run a cross-domain corpus against the adjudicator and report what is wrong.

    python agensi-skill-source/corpus.py          # failures only
    python agensi-skill-source/corpus.py -v       # every case

Each case states what must be true of the report. A case that states nothing
is still run, because a crash is a failure on its own.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "agensi-skill" / "scripts" / "adjudicate.py"


def H(name, prof=None, ev=None, **extra):
    skill = {"name": name, "status": "held"}
    if prof:
        skill["proficiency"] = prof
    if ev:
        skill["evidence"] = ev
    skill.update(extra)
    return skill


def S(name, status, ev=None, **extra):
    skill = {"name": name, "status": status}
    if ev:
        skill["evidence"] = ev
    skill.update(extra)
    return skill


CASES = []


def case(name, payload, **expect):
    CASES.append({"name": name, "payload": payload, "expect": expect})


# -- software -------------------------------------------------------------
case("backend: implication chain",
     {"target": "Backend Engineer",
      "requirements": ["SQL", "Python", "REST APIs"],
      "skills": [H("PostgreSQL", "advanced", "Ran the reporting database",
                   demonstrates=["SQL"]),
                 H("Django", "advanced", "Built the billing service",
                   demonstrates=["Python", "REST APIs"])]},
     matched={"SQL", "Python", "REST APIs"}, via={"SQL": "PostgreSQL"}, pct=100.0)

case("frontend: react does not cover react native",
     {"requirements": ["React Native"],
      "skills": [H("React", "advanced", "Built the dashboard")]},
     missing={"React Native"}, pct=0.0)

case("frontend: react native does cover react",
     {"requirements": ["React"],
      "skills": [H("React Native", "advanced", "Shipped the mobile app")]},
     matched={"React"})

case("data: advert scaffolding",
     {"requirements": ["3+ years of SQL", "Strong knowledge of Python",
                       "Hands-on experience with Pandas"],
      "skills": [H("SQL", "advanced"), H("Python", "advanced"), H("Pandas", "intermediate")]},
     pct=100.0)

case("data: machine learning parenthetical",
     {"requirements": ["Machine Learning (ML)"],
      "skills": [H("Machine Learning", "advanced", "Shipped two models")]},
     matched={"Machine Learning (ML)"}, pct=100.0)

case("devops: jenkins proves ci/cd",
     {"target": "DevOps Engineer",
      "requirements": ["Linux", "Docker", "Kubernetes", "CI/CD"],
      "skills": [H("Linux", "advanced"), H("Docker", "intermediate"),
                 H("Jenkins", "intermediate", "Maintained the pipelines",
                   demonstrates=["CI/CD"]),
                 S("Kubernetes", "learning", "Under CURRENTLY LEARNING")],
      "roadmap": {"Kubernetes": {"weeks": 4, "why": "Orchestration layer."}}},
     matched={"Linux", "Docker", "CI/CD"}, missing={"Kubernetes"},
     via={"CI/CD": "Jenkins"}, started={"Kubernetes"})

case("ml: pytorch proves deep learning",
     {"requirements": ["Deep Learning", "Python"],
      "skills": [H("PyTorch", "advanced", "Trained the ranking model",
                   demonstrates=["Deep Learning", "Python"])]},
     pct=100.0)

case("security: no vocabulary needed",
     {"requirements": ["Threat modelling", "SIEM", "Incident response"],
      "skills": [H("Splunk", "advanced", "Ran detections", demonstrates=["SIEM"]),
                 H("Incident response", "advanced", "On-call lead")]},
     matched={"SIEM", "Incident response"}, missing={"Threat modelling"})

case("qa: selenium proves test automation",
     {"requirements": ["Test automation", "Manual testing"],
      "skills": [H("Selenium", "intermediate", "Wrote the regression suite",
                   demonstrates=["Test automation"])]},
     matched={"Test automation"}, missing={"Manual testing"})

case("mobile: swift proves ios",
     {"requirements": ["iOS development"],
      "skills": [H("Swift", "advanced", "Shipped four App Store releases",
                   demonstrates=["iOS development"])]},
     pct=100.0)

# -- healthcare -----------------------------------------------------------
case("nurse: icu",
     {"target": "Registered Nurse (ICU)",
      "requirements": ["Triage", "IV cannulation", "ACLS certification", "Epic EHR"],
      "skills": [H("Triage", "advanced", "Led triage on a 40-bed floor"),
                 H("IV cannulation", "advanced", "Central and peripheral lines"),
                 H("Epic", "intermediate", "Charted all care in Epic",
                   aka=["Epic EHR"]),
                 S("ACLS certification", "learning", "Exam booked")],
      "roadmap": {"ACLS certification": {"weeks": 3, "why": "Required for ICU posts."}}},
     matched={"Triage", "IV cannulation", "Epic EHR"}, missing={"ACLS certification"},
     started={"ACLS certification"})

case("nurse: 2 ml is not machine learning",
     {"requirements": ["Machine Learning"],
      "skills": [H("Phlebotomy", "advanced", "Drew 2 ml EDTA samples")],
      "considered_and_rejected": [{"text": "2 ml EDTA", "why": "millilitres, not ML"}]},
     missing={"Machine Learning"}, pct=0.0, rejected=1)

case("pharmacist",
     {"requirements": ["Dispensing", "Clinical screening", "Controlled drugs"],
      "skills": [H("Dispensing", "advanced"), H("Clinical screening", "intermediate"),
                 S("Controlled drugs", "denied", "States no CD responsibility")]},
     missing={"Controlled drugs"}, excluded={"Controlled drugs"})

case("lab technician",
     {"requirements": ["PCR", "Sample preparation", "GLP"],
      "skills": [H("qPCR", "advanced", "Ran qPCR assays daily", demonstrates=["PCR"]),
                 H("Sample preparation", "advanced")]},
     matched={"PCR", "Sample preparation"}, missing={"GLP"})

# -- engineering / construction ------------------------------------------
case("structural engineer",
     {"target": "Structural Engineer",
      "requirements": ["BIM", "CAD", "Project management", "Eurocode design"],
      "skills": [H("Revit", "advanced", "BIM models for three towers",
                   demonstrates=["BIM", "CAD"]),
                 H("Primavera P6", "intermediate", demonstrates=["Project management"]),
                 S("Eurocode 2", "learning")],
      "roadmap": {"Eurocode design": {"weeks": 6, "why": "Governing design code."}}},
     matched={"BIM", "CAD", "Project management"}, missing={"Eurocode design"},
     via={"BIM": "Revit", "CAD": "Revit"})

case("civil: autocad does not prove revit",
     {"requirements": ["Revit"],
      "skills": [H("AutoCAD", "advanced", "Drafted site plans", demonstrates=["CAD"])]},
     missing={"Revit"}, pct=0.0)

case("mechanical engineer",
     {"requirements": ["FEA", "GD&T", "SolidWorks"],
      "skills": [H("ANSYS", "advanced", "Ran structural FEA", demonstrates=["FEA"]),
                 H("SolidWorks", "advanced")]},
     matched={"FEA", "SolidWorks"}, missing={"GD&T"})

case("electrician",
     {"requirements": ["BS 7671", "Testing and inspection", "Fault finding"],
      "skills": [H("BS 7671", "advanced", "18th edition qualified"),
                 H("Fault finding", "advanced")]},
     missing={"Testing and inspection"})

# -- finance / legal ------------------------------------------------------
case("chartered accountant",
     {"target": "Chartered Accountant",
      "requirements": ["IFRS", "Statutory audit", "SAP FICO", "Transfer pricing"],
      "skills": [H("IFRS", "advanced", "Prepared consolidated statements"),
                 H("SAP FICO", "intermediate"),
                 H("Statutory audit", "advanced", "Led audits for six listed clients"),
                 S("Transfer pricing", "learning", "Studying the TP module")],
      "roadmap": {"Transfer pricing": {"weeks": 8, "why": "Core for group advisory."}}},
     matched={"IFRS", "Statutory audit", "SAP FICO"}, missing={"Transfer pricing"},
     started={"Transfer pricing"})

case("auditor: third party",
     {"requirements": ["Internal audit", "SOX"],
      "skills": [H("Internal audit", "advanced"),
                 S("SOX", "third_party", "Worked alongside the SOX team")]},
     missing={"SOX"}, excluded={"SOX"})

case("paralegal",
     {"requirements": ["Legal research", "E-discovery", "Bundling"],
      "skills": [H("Westlaw", "advanced", "Daily research", demonstrates=["Legal research"]),
                 H("Relativity", "intermediate", demonstrates=["E-discovery"])]},
     matched={"Legal research", "E-discovery"}, missing={"Bundling"})

case("solicitor: scoped denial is held",
     {"requirements": ["Contract drafting"],
      "skills": [H("Contract drafting", "beginner",
                   "No standalone drafting experience, but drafted under supervision")]},
     matched={"Contract drafting"}, pct=100.0)

# -- education / creative / service --------------------------------------
case("teacher",
     {"requirements": ["Lesson planning", "Safeguarding", "SEN support"],
      "skills": [H("Lesson planning", "advanced"), H("Safeguarding", "intermediate")]},
     missing={"SEN support"})

case("chef",
     {"requirements": ["Menu development", "HACCP", "Pastry"],
      "skills": [H("Menu development", "advanced"), H("HACCP", "intermediate")],
      "roadmap": {"Pastry": {"weeks": 12, "why": "Needed for the dessert section."}}},
     missing={"Pastry"}, weeks={"Pastry": 12})

case("graphic designer",
     {"requirements": ["Typography", "Adobe Illustrator", "Brand identity"],
      "skills": [H("Illustrator", "advanced", aka=["Adobe Illustrator"]),
                 H("Brand identity", "intermediate")]},
     matched={"Adobe Illustrator", "Brand identity"}, missing={"Typography"})

case("ux designer",
     {"requirements": ["Wireframing", "User research", "Figma"],
      "skills": [H("Figma", "advanced", demonstrates=["Wireframing"]),
                 H("User research", "intermediate")]},
     pct=100.0)

case("translator",
     {"requirements": ["Legal translation", "CAT tools", "Proofreading"],
      "skills": [H("SDL Trados", "advanced", demonstrates=["CAT tools"]),
                 H("Proofreading", "advanced")]},
     matched={"CAT tools", "Proofreading"}, missing={"Legal translation"})

case("journalist",
     {"requirements": ["Investigative reporting", "FOI requests", "Subediting"],
      "skills": [H("Investigative reporting", "advanced"), H("FOI requests", "intermediate")]},
     missing={"Subediting"})

case("social worker",
     {"requirements": ["Safeguarding", "Care Act assessments", "Court reports"],
      "skills": [H("Safeguarding", "advanced"), H("Care Act assessments", "advanced")]},
     missing={"Court reports"})

case("pilot",
     {"requirements": ["ATPL", "Type rating A320", "CRM"],
      "skills": [H("ATPL", "advanced", "Frozen ATPL"), H("CRM", "intermediate")]},
     missing={"Type rating A320"})

case("logistics planner",
     {"requirements": ["Demand planning", "SAP", "Route optimisation"],
      "skills": [H("SAP APO", "advanced", demonstrates=["SAP", "Demand planning"])]},
     matched={"SAP", "Demand planning"}, missing={"Route optimisation"})

case("hr generalist",
     {"requirements": ["Employee relations", "TUPE", "Payroll"],
      "skills": [H("Employee relations", "advanced"), H("Payroll", "intermediate")]},
     missing={"TUPE"})

case("marketing",
     {"requirements": ["SEO", "Paid social", "Marketing automation"],
      "skills": [H("Google Analytics", "advanced"),
                 H("HubSpot", "intermediate", demonstrates=["Marketing automation"])]},
     matched={"Marketing automation"}, missing={"SEO", "Paid social"})

case("sales",
     {"requirements": ["Pipeline management", "Salesforce", "Cold outreach"],
      "skills": [H("Salesforce", "advanced", demonstrates=["Pipeline management"]),
                 H("Cold outreach", "intermediate")]},
     pct=100.0)

# -- traps ----------------------------------------------------------------
case("trap: R&D team is not R",
     {"requirements": ["R"],
      "skills": [H("Python", "advanced", "Supported the R&D team")],
      "considered_and_rejected": [{"text": "the R&D team", "why": "not the R language"}]},
     missing={"R"}, pct=0.0, rejected=1)

case("trap: present is not presentation",
     {"requirements": ["Presentation skills"],
      "skills": [H("Python", "advanced", "2021 - present")]},
     missing={"Presentation skills"})

case("trap: M.C.A. is not C",
     {"requirements": ["C"], "skills": [H("Python", "advanced", "M.C.A. 2022")]},
     missing={"C"})

case("trap: CV is not computer vision",
     {"requirements": ["Computer Vision"],
      "skills": [H("Recruitment", "advanced", "CV screening")]},
     missing={"Computer Vision"})

case("trap: java is not javascript",
     {"requirements": ["JavaScript"], "skills": [H("Java", "advanced")]},
     missing={"JavaScript"}, pct=0.0)

case("trap: sql does not cover sql server",
     {"requirements": ["SQL Server"], "skills": [H("SQL", "advanced")]},
     missing={"SQL Server"})

case("trap: implication is one-directional",
     {"requirements": ["PostgreSQL"],
      "skills": [H("SQL", "advanced", demonstrates=[])],
      "implications": {"postgresql": ["sql"]}},
     missing={"PostgreSQL"}, pct=0.0)

case("trap: cyclic implications do not hang",
     {"requirements": ["C"],
      "skills": [H("A", "advanced")],
      "implications": {"a": ["b"], "b": ["c"], "c": ["a"]}},
     matched={"C"})

case("trap: duplicate requirements collapse",
     {"requirements": ["SQL", "3+ years of SQL", "Strong knowledge of SQL"],
      "skills": [H("SQL", "advanced")]},
     total=1, pct=100.0)

case("trap: degree does not prove syllabus",
     {"requirements": ["Data Structures"],
      "skills": [H("Computer Science degree", "advanced", "BSc Computer Science")]},
     missing={"Data Structures"})

case("trap: expert systems is not systems",
     {"requirements": ["Expert Systems"],
      "skills": [H("Systems", "advanced", "Systems administration")]},
     missing={"Expert Systems"})

case("trap: no roadmap supplied means none reported",
     {"requirements": ["Kubernetes"], "skills": [H("Docker", "advanced")]},
     missing={"Kubernetes"}, weeks={"Kubernetes": None})

case("trap: unclear does not count",
     {"requirements": ["Terraform"],
      "skills": [S("Terraform", "unclear", "Appears in a team tools list")]},
     missing={"Terraform"}, excluded={"Terraform"})

case("trap: aka matches the requirement",
     {"requirements": ["Postgres"],
      "skills": [H("PostgreSQL", "advanced", aka=["Postgres"])]},
     matched={"Postgres"}, pct=100.0)

case("trap: priority overrides advert order",
     {"requirements": ["AAA", "BBB"],
      "skills": [H("Nothing", "advanced")],
      "roadmap": {"BBB": {"priority": 1}, "AAA": {"priority": 2}}},
     order=["BBB", "AAA"])


def run(payload):
    result = subprocess.run(
        [sys.executable, "-I", str(SCRIPT)],
        input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        return None, result.stderr.strip()
    return json.loads(result.stdout), None


def check(report, expect):
    gap = report["gap"]
    bad = []
    if "pct" in expect and gap["match_percentage"] != expect["pct"]:
        bad.append(f"pct {gap['match_percentage']} != {expect['pct']}")
    if "total" in expect and gap["requirements_total"] != expect["total"]:
        bad.append(f"total {gap['requirements_total']} != {expect['total']}")
    if "matched" in expect and not expect["matched"] <= set(gap["matched"]):
        bad.append(f"matched {sorted(gap['matched'])} missing {sorted(expect['matched'] - set(gap['matched']))}")
    if "missing" in expect and not expect["missing"] <= set(gap["missing"]):
        bad.append(f"missing {sorted(gap['missing'])} lacks {sorted(expect['missing'] - set(gap['missing']))}")
    for req, via in expect.get("via", {}).items():
        if gap["matched_via"].get(req) != via:
            bad.append(f"matched_via[{req}] = {gap['matched_via'].get(req)!r} != {via!r}")
    if "excluded" in expect:
        names = {s["name"] for s in report["skills_excluded"]}
        if not expect["excluded"] <= names:
            bad.append(f"excluded {sorted(names)} lacks {sorted(expect['excluded'] - names)}")
    if "started" in expect:
        started = {s["skill"] for s in report["roadmap"] if s["already_started"]}
        if not expect["started"] <= started:
            bad.append(f"already_started {sorted(started)} lacks {sorted(expect['started'] - started)}")
    for skill, weeks in expect.get("weeks", {}).items():
        got = next((s["estimated_weeks"] for s in report["roadmap"] if s["skill"] == skill), "ABSENT")
        if got != weeks:
            bad.append(f"weeks[{skill}] = {got!r} != {weeks!r}")
    if "order" in expect:
        got = [s["skill"] for s in report["roadmap"]]
        if got != expect["order"]:
            bad.append(f"roadmap order {got} != {expect['order']}")
    if "rejected" in expect and len(report["considered_and_rejected"]) != expect["rejected"]:
        bad.append(f"rejected {len(report['considered_and_rejected'])} != {expect['rejected']}")
    return bad


def main() -> int:
    verbose = "-v" in sys.argv
    failures = 0
    for item in CASES:
        report, error = run(item["payload"])
        if error:
            print(f"  CRASH  {item['name']}\n         {error}")
            failures += 1
            continue
        bad = check(report, item["expect"])
        if bad:
            failures += 1
            print(f"  FAIL   {item['name']}")
            for line in bad:
                print(f"         {line}")
        elif verbose:
            print(f"  ok     {item['name']}")
    print(f"\n{len(CASES) - failures}/{len(CASES)} cases pass")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
