#!/usr/bin/env python3
"""Adjudicate a skill-gap analysis.

The agent reads the resume and the target, because understanding documents in
any format, language and domain is what a language model is good at. This
script then judges what the agent found, because applying the same rules the
same way every time is what a language model is bad at.

It takes JSON on stdin and writes JSON or Markdown on stdout:

    {
      "target": "Backend Engineer",
      "requirements": ["Python", "SQL", "Docker"],
      "skills": [
        {"name": "PostgreSQL", "status": "held", "proficiency": "advanced",
         "evidence": "Ran the reporting database for two years"},
        {"name": "Docker", "status": "learning",
         "evidence": "Resume says currently learning Docker"}
      ],
      "implications": {"snowflake": ["sql"]}
    }

Rules it enforces, which the agent cannot be trusted to apply consistently:

  1. Only a skill marked "held" can satisfy anything. An intention, a denial
     or somebody else's stack is excluded by structure, not by guesswork.
  2. A general skill never satisfies a more specific requirement. React does
     not cover React Native; SQL does not cover SQL Server.
  3. Implication is one-directional. PostgreSQL demonstrates SQL; SQL
     demonstrates nothing about PostgreSQL.
  4. Scoring, ordering and tie-breaks are deterministic: the same input
     always produces the same output, byte for byte.

Standard library only, Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

# ---------------------------------------------------------------------------
# Embedded seed data. These are a STARTING POINT, not a closed world: the
# caller extends them per request via "implications", and any skill or
# requirement name is accepted whether or not it appears here.
# ---------------------------------------------------------------------------

ALIASES = {
    "5g": "5g technology",
    "5g network": "5g technology",
    "5g nr": "5g technology",
    "ai": "artificial intelligence",
    "algo": "algorithms",
    "c sharp": "c#",
    "cv": "computer vision",
    "dl": "deep learning",
    "ds": "data structures",
    "golang": "go",
    "iiot": "industrial iot",
    "industrial internet of things": "industrial iot",
    "js": "javascript",
    "k8s": "kubernetes",
    "micro services": "microservices",
    "micro-services": "microservices",
    "ml": "machine learning",
    "nlp": "natural language processing",
    "node": "node.js",
    "object-oriented": "object oriented programming",
    "object-oriented programming": "object oriented programming",
    "oop": "object oriented programming",
    "oops": "object oriented programming",
    "postgres": "postgresql",
    "py": "python",
    "rest apis": "rest api",
    "sklearn": "scikit-learn",
    "ts": "typescript"
}
SKILL_IMPLIES = {
    "angular": [
        "html",
        "javascript"
    ],
    "aws": [
        "cloud computing"
    ],
    "azure": [
        "cloud computing"
    ],
    "bash": [
        "linux"
    ],
    "bitbucket": [
        "git"
    ],
    "bootstrap": [
        "css"
    ],
    "circleci": [
        "ci/cd"
    ],
    "deep learning": [
        "machine learning"
    ],
    "django": [
        "python"
    ],
    "express": [
        "node.js"
    ],
    "fastapi": [
        "python"
    ],
    "flask": [
        "python"
    ],
    "gcp": [
        "cloud computing"
    ],
    "github": [
        "git"
    ],
    "github actions": [
        "ci/cd"
    ],
    "gitlab": [
        "git"
    ],
    "gitlab ci": [
        "ci/cd"
    ],
    "google cloud": [
        "cloud computing"
    ],
    "hibernate": [
        "java"
    ],
    "jenkins": [
        "ci/cd"
    ],
    "jquery": [
        "javascript"
    ],
    "keras": [
        "deep learning",
        "python"
    ],
    "kubernetes": [
        "docker"
    ],
    "laravel": [
        "php"
    ],
    "mariadb": [
        "sql"
    ],
    "matplotlib": [
        "data visualization",
        "python"
    ],
    "ms project": [
        "project management"
    ],
    "mysql": [
        "sql"
    ],
    "next.js": [
        "react"
    ],
    "node.js": [
        "javascript"
    ],
    "numpy": [
        "python"
    ],
    "oracle": [
        "sql"
    ],
    "pandas": [
        "python"
    ],
    "postgresql": [
        "sql"
    ],
    "power bi": [
        "data visualization"
    ],
    "primavera p6": [
        "project management"
    ],
    "pytorch": [
        "deep learning",
        "python"
    ],
    "rails": [
        "ruby"
    ],
    "react": [
        "html",
        "javascript"
    ],
    "react native": [
        "react"
    ],
    "scikit-learn": [
        "machine learning",
        "python"
    ],
    "selenium": [
        "testing"
    ],
    "spring": [
        "java"
    ],
    "spring boot": [
        "java"
    ],
    "sqlite": [
        "sql"
    ],
    "svelte": [
        "html",
        "javascript"
    ],
    "tableau": [
        "data visualization"
    ],
    "tailwind css": [
        "css"
    ],
    "tensorflow": [
        "deep learning",
        "python"
    ],
    "terraform": [
        "cloud computing"
    ],
    "travis ci": [
        "ci/cd"
    ],
    "typescript": [
        "javascript"
    ],
    "vue": [
        "html",
        "javascript"
    ]
}
LEARNING_RESOURCES = {
    "_demand_rank": {
        "python": 100,
        "sql": 95,
        "git": 92,
        "data structures": 90,
        "algorithms": 88,
        "javascript": 85,
        "object oriented programming": 84,
        "html": 83,
        "rest api": 82,
        "css": 81,
        "linux": 80,
        "docker": 78,
        "react": 75,
        "machine learning": 72,
        "deep learning": 70,
        "cloud computing": 68,
        "aws": 66,
        "java": 64,
        "pandas": 62,
        "statistics": 60,
        "testing": 58,
        "node.js": 57,
        "ci/cd": 56,
        "typescript": 54,
        "kubernetes": 52,
        "numpy": 50,
        "scikit-learn": 48,
        "pytorch": 47,
        "tensorflow": 46,
        "azure": 44,
        "c#": 42,
        "c++": 41,
        "spring boot": 40,
        "microservices": 38,
        "data analytics": 36,
        "data visualization": 34,
        "cybersecurity": 33,
        "excel": 32,
        "terraform": 30,
        "bash": 28,
        "networking": 26,
        "c": 25,
        "react native": 24,
        "swift": 22,
        "project management": 21,
        "cryptography": 20,
        "network programming": 19,
        "microcontrollers": 18,
        "rtos": 17,
        "industrial iot": 16,
        "5g technology": 15,
        "autocad": 14,
        "construction management": 13
    },
    "skills": {
        "python": {
            "weeks": 4,
            "why": "Python appears in more internship listings than any other language and underpins the data and ML tracks.",
            "resources": [
                {
                    "title": "The Python Tutorial",
                    "provider": "Python.org",
                    "url": "https://docs.python.org/3/tutorial/"
                },
                {
                    "title": "Programming in Python",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Write a command-line tool that reads a CSV, filters it and writes a summary report."
        },
        "sql": {
            "weeks": 3,
            "why": "Almost every backend, analytics and data role expects you to query a relational database unaided.",
            "resources": [
                {
                    "title": "PostgreSQL Tutorial",
                    "provider": "PostgreSQL",
                    "url": "https://www.postgresql.org/docs/current/tutorial.html"
                },
                {
                    "title": "Database Management System",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Model a small library system and answer ten questions about it using joins and aggregates."
        },
        "git": {
            "weeks": 1,
            "why": "Version control is assumed from day one; interviewers notice when branching and rebasing are unfamiliar.",
            "resources": [
                {
                    "title": "Pro Git",
                    "provider": "git-scm",
                    "url": "https://git-scm.com/book/en/v2"
                }
            ],
            "practice": "Take an existing project, branch it, make two conflicting changes and resolve the merge by hand."
        },
        "data structures": {
            "weeks": 6,
            "why": "Technical screens are still built almost entirely on arrays, maps, trees and graphs.",
            "resources": [
                {
                    "title": "Data Structures and Algorithms",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Implement a hash map and a binary search tree from scratch, with tests."
        },
        "algorithms": {
            "weeks": 6,
            "why": "Complexity reasoning is the thing interviewers probe hardest in a first screen.",
            "resources": [
                {
                    "title": "Design and Analysis of Algorithms",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Solve and then explain the time and space complexity of twenty problems out loud."
        },
        "javascript": {
            "weeks": 4,
            "why": "Required for any frontend role and for most full-stack ones.",
            "resources": [
                {
                    "title": "Learn web development",
                    "provider": "MDN",
                    "url": "https://developer.mozilla.org/en-US/docs/Learn"
                }
            ],
            "practice": "Build an interactive page with no framework, using only fetch and the DOM API."
        },
        "object oriented programming": {
            "weeks": 3,
            "why": "Listed as OOPS by nearly every Indian internship posting and asked about directly in interviews.",
            "resources": [
                {
                    "title": "Object Oriented Programming",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Refactor a procedural script into classes and justify each boundary you drew."
        },
        "linux": {
            "weeks": 2,
            "why": "Deployment targets are Linux, so shell fluency is assumed in backend, cloud and DevOps work.",
            "resources": [
                {
                    "title": "Linux Journey",
                    "provider": "Linux Journey",
                    "url": "https://linuxjourney.com/"
                }
            ],
            "practice": "Set up a virtual machine and deploy something to it using only the terminal."
        },
        "docker": {
            "weeks": 2,
            "why": "Containerisation is the standard way work is packaged and handed between teams.",
            "resources": [
                {
                    "title": "Get started with Docker",
                    "provider": "Docker",
                    "url": "https://docs.docker.com/get-started/"
                }
            ],
            "practice": "Containerise one of your existing projects and add a docker-compose file for its database."
        },
        "react": {
            "weeks": 4,
            "why": "The dominant frontend framework in Indian startup and services hiring.",
            "resources": [
                {
                    "title": "Learn React",
                    "provider": "react.dev",
                    "url": "https://react.dev/learn"
                }
            ],
            "practice": "Rebuild a page you like, with real data loading, error and empty states."
        },
        "machine learning": {
            "weeks": 8,
            "why": "Asked for across data, research and increasingly ordinary product roles.",
            "resources": [
                {
                    "title": "scikit-learn User Guide",
                    "provider": "scikit-learn",
                    "url": "https://scikit-learn.org/stable/user_guide.html"
                },
                {
                    "title": "Introduction to Machine Learning",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Take one dataset end to end: split, baseline, model, evaluate honestly, write up what failed."
        },
        "deep learning": {
            "weeks": 8,
            "why": "Listed by almost every company in this dataset, usually alongside a Python requirement.",
            "resources": [
                {
                    "title": "Dive into Deep Learning",
                    "provider": "d2l.ai",
                    "url": "https://d2l.ai/"
                },
                {
                    "title": "PyTorch Tutorials",
                    "provider": "PyTorch",
                    "url": "https://pytorch.org/tutorials/"
                }
            ],
            "practice": "Train a small image or text classifier and report where it fails, not just its accuracy."
        },
        "cloud computing": {
            "weeks": 4,
            "why": "Cloud literacy separates candidates who can ship from those who can only build locally.",
            "resources": [
                {
                    "title": "Getting Started",
                    "provider": "AWS",
                    "url": "https://aws.amazon.com/getting-started/"
                }
            ],
            "practice": "Deploy a working service on a free tier and document what it costs to run."
        },
        "aws": {
            "weeks": 4,
            "why": "The most widely requested cloud provider in job listings.",
            "resources": [
                {
                    "title": "Getting Started",
                    "provider": "AWS",
                    "url": "https://aws.amazon.com/getting-started/"
                }
            ],
            "practice": "Put a static site on S3 and a small API behind Lambda, then tear both down cleanly."
        },
        "java": {
            "weeks": 6,
            "why": "Still the backbone of banking and IT-services hiring in India.",
            "resources": [
                {
                    "title": "Learn Java",
                    "provider": "dev.java",
                    "url": "https://dev.java/learn/"
                }
            ],
            "practice": "Build a small REST service and write unit tests for its business logic."
        },
        "pandas": {
            "weeks": 2,
            "why": "The default tool for any data-handling task in Python.",
            "resources": [
                {
                    "title": "Getting started",
                    "provider": "pandas",
                    "url": "https://pandas.pydata.org/docs/getting_started/index.html"
                }
            ],
            "practice": "Clean a genuinely messy public CSV and document every assumption you made."
        },
        "numpy": {
            "weeks": 1,
            "why": "Underlies pandas, scikit-learn and every numerical library you will touch.",
            "resources": [
                {
                    "title": "NumPy: the absolute basics",
                    "provider": "NumPy",
                    "url": "https://numpy.org/doc/stable/user/absolute_beginners.html"
                }
            ],
            "practice": "Reimplement a loop-based calculation using vectorised operations and measure the speedup."
        },
        "scikit-learn": {
            "weeks": 3,
            "why": "The standard classical-ML toolkit and what most ML interview questions assume.",
            "resources": [
                {
                    "title": "User Guide",
                    "provider": "scikit-learn",
                    "url": "https://scikit-learn.org/stable/user_guide.html"
                }
            ],
            "practice": "Build a pipeline with proper cross-validation and no leakage between train and test."
        },
        "tensorflow": {
            "weeks": 5,
            "why": "Named directly in several listings, particularly at Google.",
            "resources": [
                {
                    "title": "Tutorials",
                    "provider": "TensorFlow",
                    "url": "https://www.tensorflow.org/tutorials"
                }
            ],
            "practice": "Port a model you already trained in another framework and compare the results."
        },
        "statistics": {
            "weeks": 5,
            "why": "The difference between running a model and knowing whether its result means anything.",
            "resources": [
                {
                    "title": "Introduction to Probability and Statistics",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Take a published claim and work out whether its sample size could support it."
        },
        "data analytics": {
            "weeks": 4,
            "why": "Requested across manufacturing, energy and banking listings, not only tech.",
            "resources": [
                {
                    "title": "Data Analytics with Python",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Answer a real question with a public dataset and present it in one page."
        },
        "data visualization": {
            "weeks": 2,
            "why": "Analysis that cannot be read by a non-specialist rarely changes anything.",
            "resources": [
                {
                    "title": "Matplotlib Tutorials",
                    "provider": "Matplotlib",
                    "url": "https://matplotlib.org/stable/tutorials/index.html"
                }
            ],
            "practice": "Take one chart you have made and redraw it so the conclusion is obvious without explanation."
        },
        "testing": {
            "weeks": 2,
            "why": "The quickest way to look senior: candidates who test are visibly rarer than those who do not.",
            "resources": [
                {
                    "title": "pytest documentation",
                    "provider": "pytest",
                    "url": "https://docs.pytest.org/en/stable/"
                }
            ],
            "practice": "Add tests to an existing untested project until a real bug surfaces."
        },
        "ci/cd": {
            "weeks": 2,
            "why": "Expected in any team that ships more than once a month.",
            "resources": [
                {
                    "title": "GitHub Actions documentation",
                    "provider": "GitHub",
                    "url": "https://docs.github.com/en/actions"
                }
            ],
            "practice": "Add a workflow that runs your tests on every push and blocks merges when they fail."
        },
        "typescript": {
            "weeks": 3,
            "why": "The default for new frontend codebases.",
            "resources": [
                {
                    "title": "TypeScript Handbook",
                    "provider": "Microsoft",
                    "url": "https://www.typescriptlang.org/docs/handbook/intro.html"
                }
            ],
            "practice": "Convert a JavaScript project and remove every `any` you add along the way."
        },
        "kubernetes": {
            "weeks": 4,
            "why": "The orchestration layer most production container workloads run on.",
            "resources": [
                {
                    "title": "Kubernetes Tutorials",
                    "provider": "Kubernetes",
                    "url": "https://kubernetes.io/docs/tutorials/"
                }
            ],
            "practice": "Run a two-service app locally on kind or minikube with a service and an ingress."
        },
        "azure": {
            "weeks": 4,
            "why": "Named directly in Microsoft listings and common in enterprise work.",
            "resources": [
                {
                    "title": "Azure documentation",
                    "provider": "Microsoft",
                    "url": "https://learn.microsoft.com/en-us/azure/"
                }
            ],
            "practice": "Deploy a web app and connect it to a managed database."
        },
        "c#": {
            "weeks": 5,
            "why": "The primary language for Microsoft-stack roles.",
            "resources": [
                {
                    "title": "C# documentation",
                    "provider": "Microsoft",
                    "url": "https://learn.microsoft.com/en-us/dotnet/csharp/"
                }
            ],
            "practice": "Build a small ASP.NET Core API with tests."
        },
        "c++": {
            "weeks": 6,
            "why": "Required for embedded, telecom and systems work, including the Nokia listing.",
            "resources": [
                {
                    "title": "C++ language reference",
                    "provider": "cppreference",
                    "url": "https://en.cppreference.com/w/cpp/language"
                }
            ],
            "practice": "Write a data structure with explicit memory management, then run it under a sanitiser."
        },
        "spring boot": {
            "weeks": 4,
            "why": "The standard Java backend framework in Indian banking and services hiring.",
            "resources": [
                {
                    "title": "Spring Guides",
                    "provider": "Spring",
                    "url": "https://spring.io/guides"
                }
            ],
            "practice": "Build a REST service with validation, error handling and an integration test."
        },
        "microservices": {
            "weeks": 3,
            "why": "Named in the HDFC Bank listing and common in enterprise architecture questions.",
            "resources": [
                {
                    "title": "Microservice Architecture patterns",
                    "provider": "microservices.io",
                    "url": "https://microservices.io/patterns/index.html"
                }
            ],
            "practice": "Split one of your monoliths in two and be honest about what got harder."
        },
        "terraform": {
            "weeks": 2,
            "why": "The most common way infrastructure is declared as code.",
            "resources": [
                {
                    "title": "Terraform Tutorials",
                    "provider": "HashiCorp",
                    "url": "https://developer.hashicorp.com/terraform/tutorials"
                }
            ],
            "practice": "Describe a small cloud environment in Terraform and rebuild it from scratch twice."
        },
        "bash": {
            "weeks": 1,
            "why": "Glue for everything in deployment and automation work.",
            "resources": [
                {
                    "title": "Bash Reference Manual",
                    "provider": "GNU",
                    "url": "https://www.gnu.org/software/bash/manual/"
                }
            ],
            "practice": "Automate a task you currently do by hand, with error handling that actually triggers."
        },
        "networking": {
            "weeks": 4,
            "why": "Underpins cloud, security and telecom roles, and explains most production failures.",
            "resources": [
                {
                    "title": "Computer Networks",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Trace exactly what happens between typing a URL and the first byte rendering."
        },
        "selenium": {
            "weeks": 2,
            "why": "The common entry point for browser automation and QA roles.",
            "resources": [
                {
                    "title": "Selenium documentation",
                    "provider": "Selenium",
                    "url": "https://www.selenium.dev/documentation/"
                }
            ],
            "practice": "Automate a multi-step form and make the test survive a slow network."
        },
        "kotlin": {
            "weeks": 4,
            "why": "The default language for new Android development.",
            "resources": [
                {
                    "title": "Get started with Kotlin",
                    "provider": "JetBrains",
                    "url": "https://kotlinlang.org/docs/getting-started.html"
                }
            ],
            "practice": "Ship a small app that persists data locally and survives rotation."
        },
        "5g technology": {
            "weeks": 6,
            "why": "Named in the Nokia telecom listing.",
            "resources": [
                {
                    "title": "Evolution of Air Interface towards 5G",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Summarise how 5G differs from LTE in latency, spectrum and network slicing."
        },
        "autocad": {
            "weeks": 4,
            "why": "The core drafting tool for civil and construction internships.",
            "resources": [
                {
                    "title": "AutoCAD technical documentation",
                    "provider": "Autodesk",
                    "url": "https://www.autodesk.com/support/technical/product/autocad"
                }
            ],
            "practice": "Draft a floor plan to scale and produce a dimensioned print sheet."
        },
        "c": {
            "weeks": 5,
            "why": "Still the base language for embedded and systems work.",
            "resources": [
                {
                    "title": "C language reference",
                    "provider": "cppreference",
                    "url": "https://en.cppreference.com/w/c"
                }
            ],
            "practice": "Write a dynamic array with manual allocation and run it under valgrind."
        },
        "css": {
            "weeks": 3,
            "why": "Required alongside HTML for any frontend role.",
            "resources": [
                {
                    "title": "CSS documentation",
                    "provider": "MDN",
                    "url": "https://developer.mozilla.org/en-US/docs/Web/CSS"
                }
            ],
            "practice": "Rebuild a page layout with grid and flexbox, no framework."
        },
        "html": {
            "weeks": 1,
            "why": "The substrate every frontend role assumes.",
            "resources": [
                {
                    "title": "HTML documentation",
                    "provider": "MDN",
                    "url": "https://developer.mozilla.org/en-US/docs/Web/HTML"
                }
            ],
            "practice": "Mark up a page using semantic elements and check it with a screen reader."
        },
        "construction management": {
            "weeks": 5,
            "why": "Named in the Shirke Construction listing.",
            "resources": [
                {
                    "title": "Construction Methods and Equipment Management",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Draw a schedule for a small build and identify the critical path."
        },
        "cryptography": {
            "weeks": 5,
            "why": "Underpins any security role.",
            "resources": [
                {
                    "title": "Crypto 101",
                    "provider": "Crypto101",
                    "url": "https://www.crypto101.io/"
                }
            ],
            "practice": "Explain why textbook RSA is unsafe and what padding fixes."
        },
        "cybersecurity": {
            "weeks": 5,
            "why": "The core requirement for security analyst roles.",
            "resources": [
                {
                    "title": "Introduction to Information Security",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Threat-model one of your own projects and write down its three weakest points."
        },
        "excel": {
            "weeks": 2,
            "why": "Still the default analysis tool in most non-tech organisations.",
            "resources": [
                {
                    "title": "Excel help and learning",
                    "provider": "Microsoft",
                    "url": "https://support.microsoft.com/en-us/excel"
                }
            ],
            "practice": "Build a pivot-table summary over a messy sheet with no manual retyping."
        },
        "industrial iot": {
            "weeks": 5,
            "why": "Named in the GAIL energy listing.",
            "resources": [
                {
                    "title": "Introduction to Industry 4.0 and Industrial IoT",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Sketch a sensor-to-dashboard pipeline and name the protocol at each hop."
        },
        "microcontrollers": {
            "weeks": 5,
            "why": "Core to embedded internships.",
            "resources": [
                {
                    "title": "Microprocessors and Microcontrollers",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Blink an LED from a timer interrupt rather than a delay loop."
        },
        "network programming": {
            "weeks": 4,
            "why": "Named in the Nokia listing and useful far beyond it.",
            "resources": [
                {
                    "title": "Beej's Guide to Network Programming",
                    "provider": "Beej",
                    "url": "https://beej.us/guide/bgnet/"
                }
            ],
            "practice": "Write a TCP echo server and client, then make it handle partial reads."
        },
        "node.js": {
            "weeks": 3,
            "why": "The server runtime for most JavaScript backends.",
            "resources": [
                {
                    "title": "Learn Node.js",
                    "provider": "OpenJS",
                    "url": "https://nodejs.org/en/learn"
                }
            ],
            "practice": "Build an API with no framework, then explain what Express would have saved."
        },
        "project management": {
            "weeks": 3,
            "why": "Named in the construction listing; useful in every role.",
            "resources": [
                {
                    "title": "Project Management",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/"
                }
            ],
            "practice": "Plan a four-week project with dependencies and a realistic buffer."
        },
        "pytorch": {
            "weeks": 5,
            "why": "The dominant research framework and common in ML job listings.",
            "resources": [
                {
                    "title": "PyTorch Tutorials",
                    "provider": "PyTorch",
                    "url": "https://pytorch.org/tutorials/"
                }
            ],
            "practice": "Write a training loop by hand before reaching for a trainer abstraction."
        },
        "rtos": {
            "weeks": 4,
            "why": "Required where embedded work has timing guarantees.",
            "resources": [
                {
                    "title": "FreeRTOS documentation",
                    "provider": "FreeRTOS",
                    "url": "https://www.freertos.org/Documentation/00-Overview"
                }
            ],
            "practice": "Run two tasks at different priorities and demonstrate preemption."
        },
        "react native": {
            "weeks": 4,
            "why": "The common cross-platform route into mobile roles.",
            "resources": [
                {
                    "title": "Get Started",
                    "provider": "React Native",
                    "url": "https://reactnative.dev/docs/getting-started"
                }
            ],
            "practice": "Ship an app to a real device, not just the simulator."
        },
        "swift": {
            "weeks": 4,
            "why": "Required for native iOS work.",
            "resources": [
                {
                    "title": "The Swift Programming Language",
                    "provider": "Apple",
                    "url": "https://docs.swift.org/swift-book/"
                }
            ],
            "practice": "Build a small app using SwiftUI and persist its state."
        },
        "rest api": {
            "weeks": 2,
            "why": "The default integration style between services and the thing backend interns build first.",
            "resources": [
                {
                    "title": "HTTP guide",
                    "provider": "MDN",
                    "url": "https://developer.mozilla.org/en-US/docs/Web/HTTP"
                }
            ],
            "practice": "Expose a small dataset over an API with correct status codes, pagination and validation."
        }
    }
}
ROLES = {
    "backend engineer": {
        "label": "Backend Engineer",
        "requirements": [
            "Python",
            "SQL",
            "REST APIs",
            "Docker",
            "Git",
            "Data Structures",
            "Algorithms",
            "Linux"
        ]
    },
    "frontend engineer": {
        "label": "Frontend Engineer",
        "requirements": [
            "JavaScript",
            "React",
            "HTML",
            "CSS",
            "Git",
            "TypeScript",
            "Testing"
        ]
    },
    "full stack engineer": {
        "label": "Full Stack Engineer",
        "requirements": [
            "JavaScript",
            "React",
            "Node.js",
            "SQL",
            "REST APIs",
            "Git",
            "Docker",
            "HTML",
            "CSS"
        ]
    },
    "data analyst": {
        "label": "Data Analyst",
        "requirements": [
            "SQL",
            "Python",
            "Pandas",
            "Data Analytics",
            "Statistics",
            "Excel",
            "Data Visualization"
        ]
    },
    "data scientist": {
        "label": "Data Scientist",
        "requirements": [
            "Python",
            "Pandas",
            "NumPy",
            "Scikit-learn",
            "Statistics",
            "Machine Learning",
            "SQL",
            "Data Visualization"
        ]
    },
    "machine learning engineer": {
        "label": "Machine Learning Engineer",
        "requirements": [
            "Python",
            "PyTorch",
            "TensorFlow",
            "Machine Learning",
            "Deep Learning",
            "Docker",
            "SQL",
            "Git"
        ]
    },
    "devops engineer": {
        "label": "DevOps Engineer",
        "requirements": [
            "Linux",
            "Docker",
            "Kubernetes",
            "CI/CD",
            "AWS",
            "Terraform",
            "Bash",
            "Git"
        ]
    },
    "mobile engineer": {
        "label": "Mobile Engineer",
        "requirements": [
            "Kotlin",
            "Swift",
            "React Native",
            "REST APIs",
            "Git",
            "Testing"
        ]
    },
    "qa engineer": {
        "label": "QA / Test Engineer",
        "requirements": [
            "Testing",
            "Selenium",
            "Python",
            "CI/CD",
            "Git",
            "SQL"
        ]
    },
    "cloud engineer": {
        "label": "Cloud Engineer",
        "requirements": [
            "AWS",
            "Azure",
            "Cloud Computing",
            "Docker",
            "Kubernetes",
            "Linux",
            "Terraform"
        ]
    },
    "cybersecurity analyst": {
        "label": "Cybersecurity Analyst",
        "requirements": [
            "Linux",
            "Networking",
            "Python",
            "Cybersecurity",
            "Cryptography",
            "Bash"
        ]
    },
    "embedded engineer": {
        "label": "Embedded Systems Engineer",
        "requirements": [
            "C",
            "C++",
            "Microcontrollers",
            "RTOS",
            "Networking",
            "Git"
        ]
    },
    "asian paints": {
        "label": "Asian Paints internship (Manufacturing)",
        "requirements": [
            "Java",
            "Python",
            "Data Analytics",
            "SQL",
            "OOPS"
        ]
    },
    "dell technologies": {
        "label": "Dell Technologies internship (Technology)",
        "requirements": [
            "Python",
            "Machine Learning",
            "Cloud Computing",
            "Deep Learning",
            "SQL"
        ]
    },
    "gail": {
        "label": "GAIL (India) Limited internship (Energy)",
        "requirements": [
            "Python",
            "Data Analytics",
            "Industrial IoT",
            "SQL"
        ]
    },
    "hdfc bank": {
        "label": "HDFC Bank internship (Banking)",
        "requirements": [
            "Java",
            "Spring Boot",
            "Microservices",
            "SQL",
            "OOPS"
        ]
    },
    "nokia": {
        "label": "Nokia internship (Telecommunications)",
        "requirements": [
            "C++",
            "Network Programming",
            "5G Technology",
            "Linux",
            "OOPS"
        ]
    },
    "wipro": {
        "label": "Wipro internship (IT Services)",
        "requirements": [
            "Java",
            "Python",
            "Cloud Computing",
            "SQL",
            "OOPS"
        ]
    },
    "google india": {
        "label": "Google India internship (Technology)",
        "requirements": [
            "Python",
            "Machine Learning",
            "TensorFlow",
            "Deep Learning",
            "OOPS"
        ]
    },
    "microsoft india": {
        "label": "Microsoft India internship (Technology)",
        "requirements": [
            "C#",
            "Azure",
            "Machine Learning",
            "Deep Learning",
            "OOPS"
        ]
    },
    "shirke construction": {
        "label": "Shirke Construction internship (Construction)",
        "requirements": [
            "AutoCAD",
            "Project Management",
            "Construction Management"
        ]
    }
}

# Only this status counts as a skill the candidate has.
HELD = "held"
STATUSES = ("held", "learning", "denied", "third_party", "unclear")
LEVELS = ("listed", "beginner", "intermediate", "advanced", "expert")


class InputError(Exception):
    """The caller sent something this script cannot judge."""


# ---------------------------------------------------------------------------
# naming
# ---------------------------------------------------------------------------

_TRAILING_PARENTHETICAL = re.compile(r"\s*\([^)]*\)\s*$")

_GRADE = (r"strong|solid|proven|demonstrable|excellent|good|basic|advanced|"
          r"expert|deep|working|practical|hands[- ]?on|extensive")

# Unambiguous advert scaffolding: a connector such as "experience with" can
# only be wrapping a skill, so stripping it is always safe.
_CONNECTOR_NOISE = re.compile(
    rf"^(?:(?:{_GRADE})\s+)?"
    r"(?:knowledge\s+of|experience\s+(?:with|in|of)|understanding\s+of|"
    r"familiarity\s+with|proficiency\s+(?:in|with)|exposure\s+to|"
    r"ability\s+to\s+use)\s+"
    r"|^\d+\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience\s+(?:with|in)\s+)?"
)

# A bare grading adjective is ambiguous: "Advanced Excel" wraps a skill, but
# "Expert Systems" IS one. Stripping it unconditionally made a candidate who
# held "Systems" satisfy an "Expert Systems" requirement. So it is stripped
# only when what remains is a skill the seed data recognises.
_GRADE_NOISE = re.compile(rf"^(?:{_GRADE})\s+")


def _recognised_names() -> set:
    known = set(ALIASES) | set(ALIASES.values()) | set(SKILL_IMPLIES)
    for parents in SKILL_IMPLIES.values():
        known |= set(parents)
    known |= set(LEARNING_RESOURCES.get("skills", {}))
    known |= set(LEARNING_RESOURCES.get("_demand_rank", {}))
    return known


def normalise(name: str) -> str:
    """Canonical form of a skill or requirement name.

    Lower-cases, collapses whitespace, drops a trailing parenthetical gloss
    and expands a known abbreviation. Without the gloss rule, "Machine
    Learning (ML)" matched nothing at all and was reported as a gap the
    candidate had already filled.
    """
    text = " ".join(str(name).strip().lower().split())
    stripped = _TRAILING_PARENTHETICAL.sub("", text).strip()
    if stripped:
        text = stripped
    return ALIASES.get(text, text)


def requirement_forms(name: str):
    """The canonical form, then a fallback with advert phrasing removed.

    Adverts write "Hands-on experience with Docker" and "3+ years of SQL",
    which matched nothing. Stripping is a FALLBACK rather than the canonical
    form on purpose: applied first it would turn the genuine skill "Expert
    Systems" into "Systems". The literal name always gets the first try.
    """
    primary = normalise(name)
    yield primary

    trimmed = _CONNECTOR_NOISE.sub("", primary).strip()
    if trimmed and trimmed != primary:
        yield ALIASES.get(trimmed, trimmed)
        return

    graded = _GRADE_NOISE.sub("", primary).strip()
    if graded and graded != primary:
        candidate = ALIASES.get(graded, graded)
        if candidate in _recognised_names():
            yield candidate


def phrase_contains(outer: list, inner: list) -> bool:
    """True when inner appears as a run of whole words inside outer."""
    if not inner or len(inner) > len(outer):
        return False
    span = len(inner)
    return any(outer[i:i + span] == inner for i in range(len(outer) - span + 1))


def covers(skill: str, requirement: str) -> bool:
    """Does holding `skill` satisfy `requirement` by name alone?

    One-directional on purpose. "machine learning engineer" covers a
    "machine learning" requirement; "react" does not cover "react native",
    and two different single words never cover each other.
    """
    a = normalise(skill)
    a_tokens = a.split()
    for b in requirement_forms(requirement):
        if a == b:
            return True
        b_tokens = b.split()
        if len(a_tokens) == 1 and len(b_tokens) == 1:
            continue
        if phrase_contains(a_tokens, b_tokens):
            return True
    return False


def implied_by(skill: str, extra: dict, _seen=None) -> set:
    """Everything `skill` transitively demonstrates.

    Cycle-safe, so a caller-supplied graph cannot hang the script.
    """
    seen = set() if _seen is None else _seen
    for parent in list(SKILL_IMPLIES.get(skill, ())) + list(extra.get(skill, ())):
        key = normalise(parent)
        if key not in seen:
            seen.add(key)
            implied_by(key, extra, seen)
    return seen


# ---------------------------------------------------------------------------
# input
# ---------------------------------------------------------------------------

def parse_skill(raw, index: int) -> dict:
    # A bare string is explicit shorthand for "held". An object that simply
    # forgets the field is not: defaulting it silently would count the skill
    # as held, which is the one thing this script exists to prevent.
    shorthand = isinstance(raw, str)
    if shorthand:
        raw = {"name": raw}
    if not isinstance(raw, dict):
        raise InputError(f"skills[{index}] must be a string or an object")
    name = str(raw.get("name", "")).strip()
    if not name:
        raise InputError(f"skills[{index}] has no name")

    if not shorthand and "status" not in raw:
        raise InputError(
            f"skills[{index}] ({name}) has no status. Give every skill object "
            f"one of: {', '.join(STATUSES)}. Use a bare string instead of an "
            f"object only when you mean held."
        )
    status = str(raw.get("status", HELD)).strip().lower().replace("-", "_")
    if status not in STATUSES:
        raise InputError(
            f"skills[{index}] ({name}) has status {status!r}; "
            f"expected one of {', '.join(STATUSES)}"
        )
    proficiency = raw.get("proficiency")
    if proficiency is not None:
        proficiency = str(proficiency).strip().lower()
        if proficiency not in LEVELS:
            raise InputError(
                f"skills[{index}] ({name}) has proficiency {proficiency!r}; "
                f"expected one of {', '.join(LEVELS)}"
            )
    return {
        "name": name,
        "status": status,
        "proficiency": proficiency,
        "evidence": str(raw.get("evidence", "")).strip(),
    }


def parse_requirement(raw, index: int) -> dict:
    if isinstance(raw, str):
        raw = {"name": raw}
    if not isinstance(raw, dict):
        raise InputError(f"requirements[{index}] must be a string or an object")
    name = str(raw.get("name", "")).strip()
    if not name:
        raise InputError(f"requirements[{index}] has no name")
    essential = raw.get("essential", True)
    return {"name": name, "essential": bool(essential)}


def resolve_requirements(payload: dict) -> tuple:
    """Requirements come from the caller, or from a named built-in profile."""
    target = payload.get("target")

    # Present-but-empty is a real answer ("compare against nothing"), and
    # differs from omitted, which means "look the target up".
    if "requirements" in payload and payload["requirements"] is not None:
        given = payload["requirements"]
        if not isinstance(given, list):
            raise InputError("requirements must be a list")
        parsed = [parse_requirement(r, i) for i, r in enumerate(given)]
        return parsed, str(target or "custom target")

    if target:
        key = " ".join(str(target).strip().lower().split())
        profile = ROLES.get(key)
        if profile:
            return (
                [{"name": r, "essential": True} for r in profile["requirements"]],
                profile.get("label", target),
            )
        raise InputError(
            f"no requirements given and {target!r} is not a built-in profile. "
            f"Pass requirements explicitly, or use one of: {', '.join(sorted(ROLES))}"
        )

    raise InputError("provide requirements, or a target naming a built-in profile")


def load_payload(stream) -> dict:
    text = stream.read()
    if not text.strip():
        raise InputError("no input: send the analysis as JSON on stdin")
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"input is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise InputError("input must be a JSON object")
    return payload


# ---------------------------------------------------------------------------
# judging
# ---------------------------------------------------------------------------

def adjudicate(payload: dict) -> dict:
    requirements, target = resolve_requirements(payload)

    raw_skills = payload.get("skills") or []
    if not isinstance(raw_skills, list):
        raise InputError("skills must be a list")
    skills = [parse_skill(s, i) for i, s in enumerate(raw_skills)]

    extra = {}
    for key, values in (payload.get("implications") or {}).items():
        extra[normalise(key)] = [normalise(v) for v in values]

    held = [s for s in skills if s["status"] == HELD]
    excluded = [s for s in skills if s["status"] != HELD]

    # Collapse duplicate requirements on their normalised name, keeping the
    # first spelling, so "Machine Learning (ML)" is not counted twice.
    seen, unique = set(), []
    for requirement in requirements:
        key = normalise(requirement["name"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(requirement)
    requirements = unique

    matched, missing, via = [], [], {}
    for requirement in requirements:
        name = requirement["name"]
        direct = next((s for s in held if covers(s["name"], name)), None)
        if direct:
            matched.append(name)
            continue
        target_keys = set(requirement_forms(name))
        indirect = next(
            (s for s in held
             if target_keys & implied_by(normalise(s["name"]), extra)),
            None,
        )
        if indirect:
            matched.append(name)
            via[name] = indirect["name"]
        else:
            missing.append(name)

    rejected = []
    for entry in (payload.get("considered_and_rejected") or []):
        if isinstance(entry, str):
            entry = {"text": entry}
        if not isinstance(entry, dict):
            raise InputError("considered_and_rejected entries must be strings or objects")
        text = str(entry.get("text", entry.get("name", ""))).strip()
        if text:
            rejected.append({"text": text, "why": str(entry.get("why", "")).strip()})

    total = len(requirements)
    return {
        "target": target,
        "gap": {
            "requirements_total": total,
            "matched": matched,
            "matched_via": via,
            "missing": missing,
            "match_percentage": round(len(matched) / total * 100, 1) if total else 0.0,
        },
        "roadmap": build_roadmap(missing, excluded),
        "skills_counted": [
            {"name": s["name"], "proficiency": s["proficiency"], "evidence": s["evidence"]}
            for s in held
        ],
        "skills_excluded": [
            {"name": s["name"], "status": s["status"], "evidence": s["evidence"]}
            for s in excluded
        ],
        # Catching a false positive is real work, and it used to leave no
        # trace: a report from an agent that spotted every trap looked
        # identical to one from an agent that missed them all.
        "considered_and_rejected": rejected,
    }


def build_roadmap(missing: list, excluded: list = ()) -> list:
    """Order the gaps by employer demand, then attach curated guidance.

    Ties keep the order the target listed them in. A skill the resource table
    has never heard of is reported as having no study plan rather than being
    given an invented estimate.
    """
    position = {name: index for index, name in enumerate(missing)}
    demand = LEARNING_RESOURCES.get("_demand_rank", {})
    ordered = sorted(
        missing,
        key=lambda name: (-demand.get(normalise(name), 0), position[name]),
    )

    # A gap the candidate is already studying is not greenfield, and saying
    # so changes how the roadmap reads: a platform engineer told to "learn
    # Kubernetes" when his resume says he is learning it sounds like nobody
    # read it.
    in_progress = {normalise(s["name"]) for s in excluded
                   if s.get("status") == "learning"}

    roadmap = []
    for step, name in enumerate(ordered, start=1):
        key = normalise(name)
        entry = LEARNING_RESOURCES.get("skills", {}).get(key)
        roadmap.append({
            "step": step,
            "skill": name,
            "already_started": key in in_progress,
            "estimated_weeks": entry.get("weeks") if entry else None,
            "why": entry.get("why") if entry else None,
            "resources": entry.get("resources", []) if entry else [],
            "practice": entry.get("practice") if entry else None,
            "guidance": None if entry else (
                "No study plan ships for this skill. Research it rather than "
                "treating any estimate as measured."
            ),
        })
    return roadmap


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def render_markdown(report: dict) -> str:
    gap = report["gap"]
    via = gap.get("matched_via", {})
    lines = [
        f"# Skill gap report: {report['target']}",
        "",
        f"**Match: {gap['match_percentage']}%** "
        f"({len(gap['matched'])} of {gap['requirements_total']} requirements)",
        "",
        "## Requirements you already meet",
    ]
    lines += [
        f"- {name}" + (f" _(via {via[name]})_" if name in via else "")
        for name in gap["matched"]
    ] or ["- _none yet_"]

    lines += ["", "## Gaps to close"]
    lines += [f"- {name}" for name in gap["missing"]] or [
        "- _none, you meet every listed requirement_"
    ]

    if report["roadmap"]:
        lines += ["", "## Learning roadmap", ""]
        for step in report["roadmap"]:
            weeks = step.get("estimated_weeks")
            heading = f"### {step['step']}. {step['skill']}"
            if weeks:
                heading += f" ({weeks} week{'s' if weeks != 1 else ''})"
            if step.get("already_started"):
                heading += " - already started"
            lines.append(heading)
            if step.get("why"):
                lines.append(step["why"])
            if step.get("guidance"):
                lines.append(f"_{step['guidance']}_")
            lines.append("")
            for resource in step["resources"]:
                lines.append(
                    f"- [{resource['title']}]({resource['url']}) - {resource['provider']}"
                )
            if step.get("practice"):
                lines.append(f"- **Practice:** {step['practice']}")
            lines.append("")

    counted = report["skills_counted"]
    lines += ["", "## Skills counted"]
    lines += [
        "- " + s["name"] + (f" ({s['proficiency']})" if s.get("proficiency") else "")
        for s in counted
    ] or ["- _none_"]

    excluded = report["skills_excluded"]
    if excluded:
        reasons = {
            "learning": "still being learned",
            "denied": "the resume says this is not held",
            "third_party": "belongs to someone else",
            "unclear": "not clearly evidenced",
        }
        lines += ["", "## Not counted, and why", ""]
        for s in excluded:
            lines.append(f"- {s['name']} - {reasons.get(s['status'], s['status'])}")

    rejected = report.get("considered_and_rejected") or []
    if rejected:
        lines += ["", "## Looked at and ruled out", ""]
        for entry in rejected:
            suffix = f" - {entry['why']}" if entry.get("why") else ""
            lines.append(f"- {entry['text']}{suffix}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# cli
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", newline="\n")
        except (AttributeError, OSError, ValueError):
            pass

    parser = argparse.ArgumentParser(
        description="Adjudicate a skill-gap analysis supplied as JSON on stdin."
    )
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--profiles", action="store_true",
                        help="list the built-in role profiles and exit")
    parser.add_argument("--implications", action="store_true",
                        help="list the implication graph it already knows, "
                             "so you only pass the ones it is missing")
    args = parser.parse_args(argv)

    if args.profiles:
        for key in sorted(ROLES):
            print(f"{key}: {', '.join(ROLES[key]['requirements'])}")
        return 0

    if args.implications:
        for skill in sorted(SKILL_IMPLIES):
            print(f"{skill} -> {', '.join(SKILL_IMPLIES[skill])}")
        return 0

    try:
        report = adjudicate(load_payload(sys.stdin))
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "markdown":
        print(render_markdown(report))
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
