#!/usr/bin/env python3
"""Deterministic resume skill-gap analyser.

Reads resume text, extracts known skills by whole-word match, compares them
against a target role's requirements and emits a gap report with a prioritised
learning roadmap.

Standard library only, so it runs wherever Python 3.8+ runs with nothing
installed. PDF input is supported only when the caller already has a PDF text
extractor available; otherwise pass plain text.

Usage:
    python analyze_resume.py --resume resume.txt --role "backend engineer"
    python analyze_resume.py --resume resume.txt --requirements "Python,Django,SQL"
    cat resume.txt | python analyze_resume.py --role "data analyst" --format markdown
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------------------
# Embedded reference data
#
# Agensi runs each script alone from a temporary file, so it cannot read
# sibling files in the package. Everything the analyser needs therefore lives
# here. Agensi's own guidance is that data embedded in a script does not count
# toward the script-size guideline.
#
# To extend the skill, edit these three dictionaries directly.
# ---------------------------------------------------------------------------

SKILLS = {
    "technical": [
        "5g technology",
        "agile",
        "algorithms",
        "alibaba cloud",
        "android",
        "angular",
        "ansible",
        "arduino",
        "artificial intelligence",
        "asana",
        "assembly",
        "autocad",
        "aws",
        "azure",
        "backbone",
        "bash",
        "bdd",
        "bitbucket",
        "blockchain",
        "bootstrap",
        "c",
        "c#",
        "c++",
        "cassandra",
        "chef",
        "ci/cd",
        "clojure",
        "cloud computing",
        "codeigniter",
        "computer vision",
        "confluence",
        "construction management",
        "couchdb",
        "cryptocurrency",
        "cryptography",
        "css",
        "cybersecurity",
        "dart",
        "data analytics",
        "data science",
        "data structures",
        "data visualization",
        "datadog",
        "deep learning",
        "devops",
        "digitalocean",
        "django",
        "docker",
        "dynamodb",
        "elasticsearch",
        "elixir",
        "elk stack",
        "embedded systems",
        "ember",
        "erlang",
        "ethical hacking",
        "excel",
        "express",
        "fastapi",
        "figma",
        "flask",
        "flutter",
        "forensics",
        "fpga",
        "game development",
        "gcp",
        "git",
        "github",
        "gitlab",
        "go",
        "google cloud",
        "grafana",
        "grails",
        "graphql",
        "haskell",
        "hbase",
        "heroku",
        "hibernate",
        "html",
        "ibm cloud",
        "illustrator",
        "industrial iot",
        "influxdb",
        "ios",
        "iot",
        "itil",
        "java",
        "javascript",
        "jenkins",
        "jira",
        "jpa",
        "jquery",
        "kanban",
        "keras",
        "kotlin",
        "kubernetes",
        "laravel",
        "lean",
        "linode",
        "linux",
        "lua",
        "machine learning",
        "mariadb",
        "matlab",
        "matplotlib",
        "meteor",
        "microcontrollers",
        "microservices",
        "mobile development",
        "mongodb",
        "ms project",
        "mvc",
        "mvp",
        "mybatis",
        "mysql",
        "natural language processing",
        "neo4j",
        "network programming",
        "networking",
        "new relic",
        "next.js",
        "node.js",
        "numpy",
        "nuxt.js",
        "object oriented programming",
        "opengl",
        "oracle",
        "oracle cloud",
        "pandas",
        "penetration testing",
        "perl",
        "photoshop",
        "php",
        "play",
        "postgresql",
        "power bi",
        "powershell",
        "primavera p6",
        "prometheus",
        "puppet",
        "python",
        "pytorch",
        "r",
        "rails",
        "raspberry pi",
        "react",
        "react native",
        "redis",
        "rest api",
        "riak",
        "rollbar",
        "rtos",
        "ruby",
        "rust",
        "salesforce",
        "scala",
        "scikit-learn",
        "scrum",
        "selenium",
        "sentry",
        "six sigma",
        "sketch",
        "slack",
        "snowflake",
        "soa",
        "splunk",
        "spring",
        "spring boot",
        "sql",
        "sqlite",
        "statistics",
        "struts",
        "svelte",
        "swift",
        "symfony",
        "tableau",
        "tdd",
        "tensorflow",
        "terraform",
        "testing",
        "trello",
        "typescript",
        "unity",
        "unreal engine",
        "vagrant",
        "verilog",
        "vue",
        "vultr",
        "webgl",
        "xamarin"
    ],
    "soft": [
        "adaptability",
        "analytical thinking",
        "attention to detail",
        "business development",
        "collaboration",
        "communication",
        "creativity",
        "critical thinking",
        "customer service",
        "decision making",
        "leadership",
        "marketing",
        "mentoring",
        "multitasking",
        "negotiation",
        "presentation",
        "problem solving",
        "project management",
        "public speaking",
        "research",
        "sales",
        "strategic planning",
        "teamwork",
        "time management",
        "writing"
    ],
    "languages": [
        "arabic",
        "chinese",
        "dutch",
        "english",
        "french",
        "german",
        "hindi",
        "italian",
        "japanese",
        "korean",
        "norwegian",
        "portuguese",
        "russian",
        "spanish",
        "swedish"
    ],
    "aliases": {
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
}

ROLES = {
    "roles": {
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

_DATASETS = {
    "skills.json": SKILLS,
    "roles.json": ROLES,
    "learning-resources.json": LEARNING_RESOURCES,
}


def load_json(name: str) -> dict:
    """Return an embedded dataset. Kept as a function so callers read the same."""
    try:
        return _DATASETS[name]
    except KeyError:
        raise SystemExit(f"unknown dataset: {name}")


# --------------------------------------------------------------------------
# matching primitives
# --------------------------------------------------------------------------

def boundary_pattern(term: str) -> str:
    """Whole-word regex for a skill term.

    Lookarounds rather than \\b, so terms ending in punctuation such as 'c++'
    and 'c#' still match. A plain substring test would report 'r' from
    'docker' and 'sql' from 'postgresql'.

    Single letters need a stricter guard. 'C' must not match the C in 'C++',
    'M.C.A.' or 'B.Com', and 'R' must not match 'R&D' or the initial in
    'R. Sharma'. The guard therefore also rejects '+', '#', '&' and a
    neighbouring full stop, which is what Indian degree and board
    abbreviations are built from.
    """
    if len(term) == 1 and term.isalnum():
        # Also reject a following full stop, with or without a space after it,
        # so the initials in "R. K. Sharma" and "Prof. R. Mehta" are not the
        # R language.
        return r"(?<![\w+#&.])" + re.escape(term) + r"(?![\w+#&]|\s*\.\s*[A-Za-z])"
    prefix = r"(?<!\w)" if term[0].isalnum() else ""
    suffix = r"(?!\w)" if term[-1].isalnum() else ""
    return prefix + re.escape(term) + suffix


_GLUED_HEADING = re.compile(
    r"\b(SKILLS|TECHNICAL SKILLS|EXPERIENCE|WORK EXPERIENCE|EDUCATION|PROJECTS"
    r"|CERTIFICATIONS|SUMMARY|ACHIEVEMENTS|LANGUAGES|INTERNSHIPS|OBJECTIVE"
    r"|PROFILE|PUBLICATIONS|COURSEWORK)(?=[A-Z][a-z])"
)


def normalise_text(text: str) -> str:
    """Make resume text safe to match against.

    PDF and DOCX extraction routinely emits non-breaking spaces and Unicode
    dashes. Both silently break every multi-word taxonomy term: a single
    U+00A0 inside 'Data Visualization' made the skill undetectable, and a
    U+2011 in 'scikit-learn' cascaded into a false machine-learning gap.

    Newlines and tabs are preserved, because the per-line heuristics depend
    on them.
    """
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(dict.fromkeys(map(ord, "‐‑‒–—―−"), "-"))
    text = "".join(
        " " if (ch.isspace() and ch not in "\n\r\t") else ch
        for ch in text
    )
    # Extraction sometimes loses the break after a section heading, gluing it
    # to the first entry: "SKILLSPython, Git, Docker" hid Python completely.
    # Anchored on the literal heading words, and only when the next character
    # starts a new capitalised word, so it cannot fire inside ordinary text.
    return _GLUED_HEADING.sub(r"\1\n", text)


def mentions(text_lower: str, term: str) -> bool:
    """True when the term appears as a whole word."""
    if not term:
        return False
    return re.search(boundary_pattern(term), text_lower) is not None


def count_mentions(text_lower: str, term: str) -> int:
    """Whole-word occurrence count, consistent with mentions()."""
    if not term:
        return 0
    return len(re.findall(boundary_pattern(term), text_lower))


def normalise(skill: str, aliases: dict) -> str:
    s = " ".join(skill.strip().lower().split())
    return aliases.get(s, s)


def phrase_contains(outer: list, inner: list) -> bool:
    if not inner or len(inner) > len(outer):
        return False
    span = len(inner)
    return any(outer[i:i + span] == inner for i in range(len(outer) - span + 1))


def skills_match(a: str, b: str, aliases: dict) -> bool:
    """Token-aware equivalence between two skill names.

    Single-word skills must be equal, so 'java' never matches 'javascript'
    and 'c' never matches 'c++'. Multi-word skills may contain one another as
    a contiguous phrase, so 'machine learning' still matches
    'machine learning engineer'.
    """
    na, nb = normalise(a, aliases), normalise(b, aliases)
    if na == nb:
        return True
    ta, tb = na.split(), nb.split()
    if len(ta) == 1 and len(tb) == 1:
        return False
    # One-directional: the candidate's skill must contain the requirement as a
    # whole phrase, never the reverse. "React" is not "React Native", "SQL" is
    # not "SQL Server", "AWS" is not "AWS Lambda". Accepting a general skill
    # for a more specific requirement credited candidates with technologies
    # they had plainly never touched.
    return phrase_contains(ta, tb)


# --------------------------------------------------------------------------
# extraction
# --------------------------------------------------------------------------

PROFICIENCY_CUES = {
    # "principal" is deliberately absent: a school principal is not an expert
    # in whatever technology the same line happens to name.
    "expert": ("expert", "expertise", "architected", "re-architected",
               "led development", "mastery", "maintainer"),
    "advanced": ("advanced", "extensive", "designed", "optimised", "optimized",
                 "scaled", "owned", "migrated", "rewrote", "authored",
                 "spearheaded", "overhauled"),
    "intermediate": ("proficient", "experienced", "built", "developed", "implemented",
                     "shipped", "maintained", "deployed", "wrote", "integrated",
                     "automated", "delivered", "created"),
    "beginner": ("familiar", "basic", "exposure", "introductory", "coursework",
                 "tutorial", "briefly", "learning", "studied"),
}

# "listed" means the resume names the skill but offers no evidence for it,
# which is the honest reading of a bare comma-separated skills line.
LEVEL_ORDER = ["listed", "beginner", "intermediate", "advanced", "expert"]

# Phrases that turn a mention into an intention rather than a claim.
# Every cue is a verb phrase. The bare words "learning", "studying" and
# "to learn" used to be cues, which meant "Machine Learning, Deep Learning,
# Python, SQL" silently discarded everything after the first entry, and a
# project called "Learning Platform" wiped out its own tech stack. Each
# aspiration phrasing below still carries a longer cue, so nothing is lost.
ASPIRATION_CUES = (
    "want to learn", "wants to learn", "wanting to learn",
    "plan to learn", "plans to learn", "planning to learn",
    "plan to study", "plans to study", "planning to study",
    "currently learning", "currently studying", "now learning",
    "learning about", "started learning", "begun learning", "beginning to learn",
    "would like to learn", "hope to learn", "hoping to learn", "aiming to learn",
    "intend to learn", "keen to learn", "eager to learn", "yet to learn",
    "next on my list", "up next", "on my radar",
    "interested in learning", "self-studying", "self studying",
)

# These fire only when the skill follows immediately. "Interested in
# Kubernetes" is an intention; "Interested in infrastructure roles applying
# Linux, networking and bash" describes work already done, and treating the
# phrase as a clause-wide cue drove whole resumes to zero.
WEAK_ASPIRATION_CUES = ("interested in", "exploring", "keen on", "curious about")
_WEAK_CUE_REACH = 18

# Saying you have not used something must not read as having used it.
NEGATION_CUES = (
    "not familiar", "unfamiliar with", "never used", "never worked with",
    "have not used", "haven't used", "has not used", "do not know",
    "don't know", "yet to use", "yet to work",
)

# A qualifier between the negative and the noun defeated a plain substring
# list: "no prior experience with Docker" and "no production experience with
# Terraform" both read as possession.
_NEGATION_RE = re.compile(
    r"\b(no|not|never|without|zero|minimal|limited)\b[^.;!?]{0,28}?"
    r"\b(experience|exposure|familiar|familiarity|knowledge|hands[- ]?on|background)\b"
)


_BULLET_START = re.compile(r"^\s*([-*•·‣▪●\x7f]|\d+[.)])\s+")
_CLOSERS = ".!?;:"


def is_heading_like(line: str) -> bool:
    """A short, mostly upper-case row, i.e. a section heading."""
    probe = line.strip().rstrip(":")
    if not probe or len(probe.split()) > 5:
        return False
    letters = [c for c in probe if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) / len(letters) > 0.8


# A row is only treated as a continuation when the previous row ends on a word
# that cannot end a sentence. Anything looser is dangerous: an earlier version
# folded on "previous row lacks a full stop", which is the normal style of a
# student CV, and that dragged a "Currently learning" cue onto the rows below
# it and glued "...rebuilt the dashboard in React" to "Native app work was
# owned by another team", inventing React Native out of nothing.
_CONNECTOR_END = frozenset({
    "the", "a", "an", "and", "or", "with", "in", "of", "to", "for", "on",
    "at", "by", "from", "using", "via", "into", "across", "through",
    "including", "plus", "&",
})


def _ends_mid_phrase(line: str) -> bool:
    words = line.rstrip().rstrip(",;").split()
    return bool(words) and words[-1].lower() in _CONNECTOR_END


def _carries_a_cue(line_lower: str) -> bool:
    """A row claiming intent or denial must never absorb the row below it."""
    return (any(cue in line_lower for cue in ASPIRATION_CUES)
            or any(cue in line_lower for cue in NEGATION_CUES))


def fold_wrapped_lines(text: str) -> list:
    """Join a row onto the previous one only when that row was cut mid-phrase.

    A PDF wraps "Architected and scaled the Terraform platform" after "the",
    leaving Terraform on a row with no achievement verb. Folding on a trailing
    connector repairs that, and is narrow enough that it cannot reattach a
    finished thought to the next one.

    Deliberately conservative: a skill name split across the wrap, such as
    "Machine" / "Learning", is NOT rejoined here. Recovering it would mean
    folding rows that end on an ordinary word, and that is exactly what broke
    the intent guarantee.
    """
    folded = []
    for raw in text.split("\n"):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            folded.append("")
            continue
        if folded and folded[-1].strip():
            previous = folded[-1].rstrip()
            starts_its_own = (
                bool(_BULLET_START.match(line))
                or is_skill_list_line(stripped)
                or is_heading_like(stripped)
            )
            if (not starts_its_own
                    and _ends_mid_phrase(previous)
                    and not _carries_a_cue(previous.lower())):
                folded[-1] = previous + " " + stripped
                continue
        folded.append(line)
    return folded


def _cue_at_start(line_lower: str) -> bool:
    """Does the row open by declaring intent or denial?

    "Currently learning: Docker, Kubernetes" puts the cue in a label. The
    clause scan could not see past the tab or colon that follows, so the
    skills on that row were credited as held.
    """
    head = line_lower[:40]
    # Weak cues are deliberately excluded: they bind only the words that
    # follow them, never a whole row. "Interested in infrastructure roles
    # applying Linux and bash" describes work already done.
    if not (any(cue in head for cue in ASPIRATION_CUES)
            or any(cue in head for cue in NEGATION_CUES)
            or bool(_NEGATION_RE.match(line_lower.strip()))):
        return False
    # Only a label governs the whole row. If a sentence ends partway through,
    # the rest of the row is a separate statement: "I plan to study Docker
    # next year. I use Python daily." must still credit Python.
    return "." not in line_lower.rstrip(".")


def annotated_lines(text: str):
    """Yield (line, blocked) for each logical row.

    blocked marks a row whose skills are claimed rather than held, either
    because the row itself opens with a cue, or because it sits under a
    heading that does: a 'CURRENTLY LEARNING' section listed four
    technologies and every one was counted as a skill the candidate had.
    """
    section_blocked = False
    heading = ""
    for line in fold_wrapped_lines(text):
        stripped = line.strip()
        if not stripped:
            yield line, section_blocked, heading
            continue
        if is_heading_like(stripped) or stripped.endswith(":"):
            heading = stripped.lower()
            section_blocked = _cue_at_start(heading)
            yield line, section_blocked, heading
            continue
        yield line, section_blocked or _cue_at_start(stripped.lower()), heading


def mention_lines(text: str, skill: str):
    """Yield each logical line that mentions the skill as a whole word."""
    for line, _blocked, _heading in annotated_lines(text):
        if mentions(line.lower(), skill):
            yield line.strip()


def soft_skill_claimed(line_lower: str, heading_lower: str) -> bool:
    """Soft skills are ordinary English, so prose names them by accident.

    A claim needs the word "skill" on the row or on the heading above it.
    List shape alone is not enough: "B.Des, Communication Design, 2018" is a
    well-formed three-item row and it is a degree, not a claim to be a
    communicator.
    """
    return "skill" in line_lower or "skill" in heading_lower or "competenc" in heading_lower


def evidence_lines(text: str, skill: str, soft: bool = False):
    """Yield only the mentions that are not governed by a cue."""
    for line, blocked, heading in annotated_lines(text):
        if blocked:
            continue
        low = line.lower()
        if soft and not soft_skill_claimed(low, heading):
            continue
        if mentions(low, skill):
            yield line.strip()


_PARENTHETICAL = re.compile(r"\([^)]*\)")
_LIST_DELIMITER = re.compile(r"[,;|/•·▪●\x7f\t]|   +")


def is_skill_list_line(line: str) -> bool:
    """True for a bare 'Python, Git, React, Docker' line.

    Such a line is a claim, not evidence, so it must not raise a proficiency
    grade. Real resumes delimit these rows with commas, semicolons, pipes,
    slashes, bullets or tabs, and often annotate each entry: "Python
    (Expert), Git (Advanced)". The annotation used to defeat the
    short-item test and let one self-rated word grade the whole row expert,
    so parentheticals are stripped before measuring.
    """
    body = _PARENTHETICAL.sub("", line.split(":", 1)[-1])
    parts = [p.strip() for p in _LIST_DELIMITER.split(body) if p.strip()]
    return len(parts) >= 3 and all(len(p.split()) <= 3 for p in parts)


# Bullet glyphs, a tab, or a run of three or more spaces all end a clause.
# A two-column layout flattened by pdftotext puts the second column's text on
# the same physical line, so without the gutter a "Currently learning" entry
# in one column was deleting demonstrated skills from the other.
_CLAUSE_BOUNDARY = re.compile(
    r"[.;!?|•·‣▪●∙\x7f\t]|   +"
)


def _clause_before(line_lower: str, skill: str):
    """Yield the text from the start of each clause up to each mention."""
    for match in re.finditer(boundary_pattern(skill), line_lower):
        head = line_lower[:match.start()]
        starts = [m.end() for m in _CLAUSE_BOUNDARY.finditer(head)]
        yield head[starts[-1]:] if starts else head


def is_aspirational(line_lower: str, skill: str) -> bool:
    """'I want to learn Kubernetes' is not a skill the candidate has.

    Only the current clause counts as context. A fixed-width lookback reached
    back across the full stop in "I plan to study Docker next year. I use
    Python daily." and wrongly discarded Python.
    """
    for clause in _clause_before(line_lower, skill):
        if any(cue in clause for cue in ASPIRATION_CUES):
            return True
        tail = clause[-_WEAK_CUE_REACH:]
        if any(cue in tail for cue in WEAK_ASPIRATION_CUES):
            return True
    return False


def is_negated(line_lower: str, skill: str) -> bool:
    """'Not familiar with Go' is the opposite of a claim to know Go."""
    return any(
        any(cue in clause for cue in NEGATION_CUES) or _NEGATION_RE.search(clause)
        for clause in _clause_before(line_lower, skill)
    )


# Naming someone else's stack is not a claim about your own.
# Inherently external: whoever this is, it is not the candidate.
_EXTERNAL_AFTER = frozenset({
    "vendor", "vendors", "consultant", "consultants",
    "contractor", "contractors", "agency", "supplier", "suppliers",
})
# Ambiguous: "the Java team" is someone else, but "a Python developer" is
# usually the candidate describing themselves.
_GROUP_AFTER = frozenset({
    "team", "teams", "group", "groups", "squad", "squads",
    "developer", "developers", "engineer", "engineers", "department",
})
_THIRD_PARTY_AFTER = _EXTERNAL_AFTER | _GROUP_AFTER


# The construction is "<determiner> <skill> <group noun>": "the Java team",
# "with their React developers". Requiring the determiner matters, because
# the group noun alone also appears in ordinary sentences where the preceding
# word is a verb -- "negotiated vendor contracts" is the candidate's own work,
# not a vendor's.
# Markers that the group genuinely belongs to somebody else. A bare article is
# NOT one of them: "worked as a Python developer" is the single most common
# self-description on a resume, and treating it as third-party erased the
# candidate's main language and scored them zero.
_THIRD_PARTY_MARKERS = frozenset({
    "alongside", "with", "their", "our", "another", "client", "clients",
    "vendor", "vendors", "partner", "partners", "external", "offshore",
})
_SELF_DESCRIPTION = re.compile(r"\b(as|i am|i'm|was|became|hired as|joined as)\s+(a|an|the)?\s*$")


def is_third_party(line_lower: str, skill: str) -> bool:
    """'Worked alongside the Java team' does not make you a Java developer."""
    for match in re.finditer(boundary_pattern(skill), line_lower):
        # Strip a possessive but never the plural: stripping a trailing 's'
        # turned "developers" into "developer" and missed the match.
        after = line_lower[match.end(): match.end() + 32]
        after = re.sub(r"^['’]s\b", "", after.strip()).strip(" -")
        words = after.split()
        if not words:
            continue
        follower = words[0].strip(".,;:")
        if follower in _EXTERNAL_AFTER:
            return True       # "the Terraform vendor" is never the candidate
        if follower not in _GROUP_AFTER:
            continue
        before = line_lower[:match.start()]
        if _SELF_DESCRIPTION.search(before):
            continue          # "worked as a python developer" is the candidate
        recent = [w.strip(".,;:") for w in before.split()[-4:]]
        if any(word in _THIRD_PARTY_MARKERS for word in recent):
            return True
    return False


# Taxonomy entries that are also ordinary English words or non-technical
# abbreviations. They are credited only on a line that is clearly about
# technology.
AMBIGUOUS_TERMS = {
    "c", "r", "go", "cv", "ml", "dl", "play", "assembly", "excel",
    # "bootstrap confidence intervals" is standard statistics vocabulary and
    # appeared in a publications list, which then granted CSS by implication.
    "bootstrap",
}

_AMBIGUOUS_CONTEXT = (
    "skill", "language", "programming", "tech stack", "technolog",
    "proficient", "framework", "stack", "written in", "coded in",
    "developed in", "toolchain", "libraries",
)
_USAGE_PREFIX = (" in", " using", " with", " via")


def ambiguous_has_context(line_lower: str, term: str) -> bool:
    """Is this line about technology, rather than mentioning the word in passing?

    List shape alone is not enough. "Lysis buffer: 50 mM Tris, 2 ml EDTA,
    10 ml glycerol" is a perfectly well-formed three-item row, and accepting
    it turned millilitres into machine learning on a wet-lab CV. An explicit
    technical cue is required instead.
    """
    if any(cue in line_lower for cue in _AMBIGUOUS_CONTEXT):
        return True
    for match in re.finditer(boundary_pattern(term), line_lower):
        before = line_lower[max(0, match.start() - 24): match.start()].rstrip()
        if any(before.endswith(prefix) for prefix in _USAGE_PREFIX):
            return True
    return False


def has_evidence(text: str, term: str) -> bool:
    """True when the term is mentioned at least once as something already held.

    Needed wherever a requirement is matched against raw resume prose. Without
    it, "plan to study Docker next" satisfied a Docker requirement even though
    extract_skills had correctly refused to report Docker as a skill.
    """
    ambiguous = term in AMBIGUOUS_TERMS
    soft = term in set(SKILLS.get("soft", ()))
    for line in evidence_lines(text, term, soft=soft):
        low = line.lower()
        if ambiguous and not ambiguous_has_context(low, term):
            # extract_skills gates these; requirement matching has to as well,
            # or "I excel at spreadsheets" satisfies an Excel requirement that
            # detected_skills correctly refused.
            continue
        if (not is_aspirational(low, term)
                and not is_negated(low, term)
                and not is_third_party(low, term)):
            return True

    # There is deliberately no whole-document fallback here. An earlier
    # version flattened the entire resume so a multi-word requirement split by
    # a wrap could still match, and that let ANY two adjacent words across ANY
    # line break satisfy a requirement: a row ending "...rebuilt it in React"
    # followed by "Native app work was owned by another team" satisfied a
    # React Native requirement. Rows cut mid-phrase are already rejoined by
    # fold_wrapped_lines; anything beyond that invents adjacency the document
    # does not contain.
    return False


def infer_proficiency(text: str, skill: str) -> str:
    """Grade a skill from the words used on the SAME line as each mention.

    An earlier version scanned a 120-character window, which spans line
    breaks. One strong word such as 'Architected' then leaked onto every
    entry of a neighbouring skills list and graded all of them expert, so the
    signal carried no information. Restricting evidence to the line the skill
    actually appears on is what makes the grade mean anything.
    """
    best = "listed"
    for line in mention_lines(text, skill):
        if is_skill_list_line(line):
            continue
        lowered = line.lower()
        level = "beginner"
        for candidate, cues in PROFICIENCY_CUES.items():
            if any(cue in lowered for cue in cues) and \
                    LEVEL_ORDER.index(candidate) > LEVEL_ORDER.index(level):
                level = candidate
        if LEVEL_ORDER.index(level) > LEVEL_ORDER.index(best):
            best = level
    return best


def alias_index(aliases: dict) -> dict:
    """Map each canonical skill to the shorthands that expand to it.

    Aliases were only consulted when comparing two skill names, so a resume
    written as "python/django/postgres dev" produced no PostgreSQL and
    therefore no SQL. Detection has to look for the shorthand too.
    """
    index = {}
    for short, full in aliases.items():
        index.setdefault(full, []).append(short)
    return index


def extract_skills(text: str, taxonomy: dict) -> list:
    """Return the known skills the resume actually claims to have."""
    results = []
    by_canonical = alias_index(taxonomy.get("aliases", {}))
    for category in ("technical", "soft", "languages"):
        for skill in taxonomy.get(category, []):
            terms = [skill] + by_canonical.get(skill, [])
            lines = []
            for term in terms:
                ambiguous = term in AMBIGUOUS_TERMS
                for line in evidence_lines(text, term, soft=(category == "soft")):
                    # 'ml' is millilitres on a wet-lab CV, 'cv' is the document
                    # itself, 'r' is the R&D team. Gate per term, not per
                    # skill, so the shorthand is checked even when the
                    # canonical name ('machine learning') is unambiguous.
                    if ambiguous and not ambiguous_has_context(line.lower(), term):
                        continue
                    if line not in lines:
                        lines.append(line)
            if not lines:
                continue
            evidence = [
                ln for ln in lines
                if not any(is_aspirational(ln.lower(), term) for term in terms)
                and not any(is_negated(ln.lower(), term) for term in terms)
                and not any(is_third_party(ln.lower(), term) for term in terms)
            ]
            if not evidence:
                # Every mention was an intention, a denial, or someone else's.
                continue
            results.append({
                "skill": skill,
                "category": category,
                "mentions": sum(count_mentions(ln.lower(), term)
                                for ln in evidence for term in terms),
                "proficiency": (max(
                    (infer_proficiency("\n".join(evidence), term) for term in terms),
                    key=LEVEL_ORDER.index,
                ) if category == "technical" else "n/a"),
            })
    results = drop_subsumed_skills(results, text.lower())
    results.sort(key=lambda r: (-r["mentions"], r["skill"]))
    return results


def drop_subsumed_skills(results: list, text_lower: str) -> list:
    """Remove a skill that only ever appeared inside a longer skill's name.

    "Spring Boot" written once reported both 'spring' and 'spring boot', and
    "React Native" reported both 'react' and 'react native', which reads as
    two skills where the resume claims one. A shorter name is kept whenever it
    also occurs somewhere on its own.
    """
    names = [r["skill"] for r in results]
    redundant = set()
    for short in names:
        for long in names:
            if short == long or short in redundant:
                continue
            if not phrase_contains(long.split(), short.split()):
                continue
            spans = [m.span() for m in re.finditer(boundary_pattern(long), text_lower)]
            stands_alone = any(
                not any(start <= m.start() and m.end() <= end for start, end in spans)
                for m in re.finditer(boundary_pattern(short), text_lower)
            )
            if not stands_alone:
                redundant.add(short)
    return [r for r in results if r["skill"] not in redundant]


# --------------------------------------------------------------------------
# gap analysis
# --------------------------------------------------------------------------

def number_variants(term: str):
    """The term plus a naive singular/plural counterpart.

    Adverts say 'REST APIs' while resumes say 'REST API'. Applied only when
    matching a requirement against resume prose, never when extracting skills,
    so taxonomy precision is unaffected.
    """
    yield term
    if len(term) < 4 or not term[-1].isalpha():
        return
    if term.endswith("ies"):
        yield term[:-3] + "y"
    elif term.endswith("ses") or term.endswith("xes") or term.endswith("hes"):
        yield term[:-2]
    elif term.endswith("s"):
        yield term[:-1]
    else:
        yield term + "s"
        if term.endswith("y"):
            yield term[:-1] + "ies"


# ---------------------------------------------------------------------------
# Skill implication graph
#
# Knowing the key demonstrates the values. Direction matters: PostgreSQL
# demonstrates SQL, but SQL does not demonstrate PostgreSQL. Without this,
# somebody who uses PostgreSQL daily is told they lack SQL, and somebody
# expert in React is told they lack JavaScript - precisely the false gap this
# tool exists to avoid. Relations are deliberately conservative: each one is
# something a reasonable interviewer would accept as evidence.
# ---------------------------------------------------------------------------

SKILL_IMPLIES = {
    # Relational databases demonstrate SQL.
    "postgresql": ["sql"], "mysql": ["sql"], "mariadb": ["sql"],
    "sqlite": ["sql"], "oracle": ["sql"],
    # The JavaScript family. Component frameworks also demonstrate HTML,
    # since you cannot ship a React view without writing markup.
    "typescript": ["javascript"], "react": ["javascript", "html"],
    "angular": ["javascript", "html"], "vue": ["javascript", "html"],
    "svelte": ["javascript", "html"], "jquery": ["javascript"],
    "node.js": ["javascript"], "express": ["node.js"],
    "next.js": ["react"], "react native": ["react"],
    # Data-visualisation tools.
    "tableau": ["data visualization"], "power bi": ["data visualization"],
    "matplotlib": ["data visualization", "python"],
    # Python frameworks and libraries.
    "django": ["python"], "flask": ["python"], "fastapi": ["python"],
    "pandas": ["python"], "numpy": ["python"],
    "scikit-learn": ["python", "machine learning"],
    "pytorch": ["python", "deep learning"],
    "tensorflow": ["python", "deep learning"],
    "keras": ["python", "deep learning"],
    "deep learning": ["machine learning"],
    # JVM and other stacks.
    "spring boot": ["java"], "spring": ["java"], "hibernate": ["java"],
    "laravel": ["php"], "rails": ["ruby"],
    "tailwind css": ["css"], "bootstrap": ["css"],
    # Infrastructure.
    "kubernetes": ["docker"], "terraform": ["cloud computing"],
    "aws": ["cloud computing"], "azure": ["cloud computing"],
    "gcp": ["cloud computing"], "google cloud": ["cloud computing"],
    "bash": ["linux"], "selenium": ["testing"],
    # Hosting platforms demonstrate the version-control system underneath.
    "github": ["git"], "gitlab": ["git"], "bitbucket": ["git"],
    # Scheduling tools demonstrate project management.
    "primavera p6": ["project management"], "ms project": ["project management"],
}


def implied_by(skill: str, _seen=None) -> set:
    """Everything a skill transitively demonstrates.

    PyTorch implies deep learning, which in turn implies machine learning.
    """
    seen = set() if _seen is None else _seen
    for parent in SKILL_IMPLIES.get(skill, ()):
        if parent not in seen:
            seen.add(parent)
            implied_by(parent, seen)
    return seen


def word_form_variants(term: str):
    """A noun requirement, plus the verb forms a resume actually writes.

    Adverts ask for "Negotiation" and "Stakeholder Management"; resumes say
    "Negotiated vendor contracts" and "Managed a team of six". Without this a
    candidate in HR, law or teaching was told the skills that are their job
    were gaps. Requirement side only, so the taxonomy is untouched.
    """
    yield term
    head, _, last = term.rpartition(" ")
    prefix = f"{head} " if head else ""
    for base, cut, endings in (
        # No bare stem for "-ation": "presentation" would yield "present",
        # and every resume carries "2021 - present" in a date range, which
        # handed out a free Presentation match.
        ("ation", 5, ("ed", "ing")),
        ("ion", 3, ("e", "ed", "ing")),
        ("ment", 4, ("", "d", "s")),
    ):
        if last.endswith(base) and len(last) > cut + 2:
            stem = last[:-cut]
            for ending in endings:
                yield prefix + stem + ending
            if base == "ment" and stem.endswith("e"):
                yield prefix + stem[:-1] + "ing"


def requirement_met(requirement: str, candidate_skills: list, text_lower: str, aliases: dict) -> tuple:
    """Decide whether a requirement is met, and say what satisfied it.

    Returns (met, evidence). evidence is empty for a direct match, or names
    the more specific skill that demonstrates the requirement.

    Three routes, in order of directness:
      1. A taxonomy skill matches the requirement.
      2. The requirement's own wording appears in the resume. A role may name
         something the taxonomy does not know ('REST APIs', 'Data
         Structures'); without this those could never be matched.
      3. A more specific skill the candidate has demonstrates it.
    """
    for candidate in candidate_skills:
        if skills_match(candidate, requirement, aliases):
            return True, ""

    raw = " ".join(requirement.strip().lower().split())
    for base in {raw, normalise(requirement, aliases)}:
        for stem in word_form_variants(base):
            if any(has_evidence(text_lower, variant) for variant in number_variants(stem)):
                return True, ""

    target = normalise(requirement, aliases)
    for candidate in candidate_skills:
        if target in implied_by(normalise(candidate, aliases)):
            return True, candidate

    return False, ""


def analyse_gap(candidate_skills: list, requirements: list, aliases: dict, resume_text: str = "") -> dict:
    # An advert pasted as "Machine Learning (ML)" or a list with a repeated
    # entry used to inflate the denominator and emit the same roadmap step
    # twice. Collapse on the normalised form, keeping the first spelling.
    seen, unique = set(), []
    for requirement in requirements:
        key = normalise(requirement, aliases)
        if key in seen:
            continue
        seen.add(key)
        unique.append(requirement)
    requirements = unique

    text_lower = resume_text.lower()
    found, missing, via = [], [], {}
    for requirement in requirements:
        met, evidence = requirement_met(requirement, candidate_skills, text_lower, aliases)
        if met:
            found.append(requirement)
            if evidence:
                via[requirement] = evidence
        else:
            missing.append(requirement)
    total = len(requirements)
    return {
        "requirements_total": total,
        "matched": found,
        "matched_via": via,
        "missing": missing,
        "match_percentage": round(len(found) / total * 100, 1) if total else 0.0,
    }


def build_roadmap(missing: list, resources: dict, aliases: dict) -> list:
    """Order the missing skills by employer demand, then attach resources.

    Skills the resource table has never heard of are reported as having no
    study plan rather than being given a fabricated three-week estimate and
    "build one small project", which is what a non-software candidate used to
    receive for every single gap.

    Ties break on the order the target listed them, not alphabetically. An
    advert's own ordering carries intent; the alphabet carries none, and it
    was telling a brand designer to learn Excel before typography.
    """
    demand = resources.get("_demand_rank", {})
    position = {skill: index for index, skill in enumerate(missing)}
    ordered = sorted(
        missing,
        key=lambda s: (-demand.get(normalise(s, aliases), 0), position[s]),
    )

    roadmap = []
    for index, skill in enumerate(ordered, start=1):
        entry = resources.get("skills", {}).get(normalise(skill, aliases))
        # Every entry carries the same keys, so a consumer can read them
        # without checking which shape it got.
        roadmap.append({
            "step": index,
            "skill": skill,
            "estimated_weeks": entry.get("weeks") if entry else None,
            "why": entry.get("why") if entry else None,
            "resources": entry.get("resources", []) if entry else [],
            "practice": entry.get("practice") if entry else None,
            "guidance": None if entry else (
                "No study plan ships for this skill. Treat it as a gap to "
                "research, not as a measured estimate."
            ),
        })
    return roadmap


# --------------------------------------------------------------------------
# rendering
# --------------------------------------------------------------------------

def render_markdown(report: dict) -> str:
    gap = report["gap"]
    lines = [
        f"# Skill gap report: {report['target']}",
        "",
        f"**Match: {gap['match_percentage']}%** "
        f"({len(gap['matched'])} of {gap['requirements_total']} requirements)",
        "",
        "## Requirements you already meet",
    ]
    via = gap.get("matched_via", {})
    lines += [
        f"- {s}" + (f" _(via {via[s]})_" if s in via else "")
        for s in gap["matched"]
    ] or ["- _none yet_"]
    lines += ["", "## Gaps to close"]
    lines += [f"- {s}" for s in gap["missing"]] or ["- _none, you meet every listed requirement_"]

    if report["roadmap"]:
        lines += ["", "## Learning roadmap", ""]
        for step in report["roadmap"]:
            weeks = step.get("estimated_weeks")
            heading = f"### {step['step']}. {step['skill']}"
            if weeks:
                heading += f" ({weeks} week{'s' if weeks != 1 else ''})"
            lines.append(heading)
            if step.get("why"):
                lines.append(step["why"])
            if step.get("guidance"):
                lines.append(f"_{step['guidance']}_")
            lines.append("")
            for res in step["resources"]:
                lines.append(f"- [{res['title']}]({res['url']}) - {res['provider']}")
            if step.get("practice"):
                lines.append(f"- **Practice:** {step['practice']}")
            lines.append("")

    lines += ["", "## Skills detected in your resume", ""]
    if not report["detected_skills"]:
        # Previously this heading was followed by nothing at all, while the
        # other two sections said "_none yet_".
        lines.append("- _no recognised skills detected_")
    for s in report["detected_skills"]:
        suffix = f" ({s['proficiency']})" if s["proficiency"] != "n/a" else ""
        lines.append(f"- {s['skill']}{suffix}")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# cli
# --------------------------------------------------------------------------

def resolve_requirements(args, roles: dict) -> tuple:
    if args.requirements:
        return [r.strip() for r in args.requirements.split(",") if r.strip()], args.requirements_label or "custom target"
    if args.role:
        key = " ".join(args.role.strip().lower().split())
        if key not in roles["roles"]:
            available = ", ".join(sorted(roles["roles"]))
            raise SystemExit(f"unknown role {args.role!r}. Available: {available}")
        return roles["roles"][key]["requirements"], roles["roles"][key].get("label", args.role)
    raise SystemExit("provide --role or --requirements")


def main(argv=None) -> int:
    # Requirements and resumes carry accented names and non-Latin scripts.
    # Without this, printing a report containing them raised
    # UnicodeEncodeError on a non-UTF-8 console and produced no output at all.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", newline="\n")
        except (AttributeError, OSError, ValueError):
            pass

    parser = argparse.ArgumentParser(description="Deterministic resume skill-gap analyser")
    parser.add_argument("--resume", help="path to a .txt or .md resume; omit to read stdin")
    parser.add_argument("--role", help="target role key from reference/roles.json")
    parser.add_argument("--requirements", help="comma-separated requirements, overrides --role")
    parser.add_argument("--requirements-label", help="display name when using --requirements")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args(argv)

    if args.resume:
        path = Path(args.resume)
        if path.suffix.lower() in {".pdf", ".docx", ".doc"}:
            raise SystemExit(
                f"This script takes plain text, not {path.suffix}. Extract the document's "
                "text first, then pass the .txt file or pipe the text in on stdin."
            )
        if not path.exists():
            raise SystemExit(f"resume not found: {path}")
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        text = sys.stdin.read()

    if not text.strip():
        raise SystemExit("empty resume text")

    text = normalise_text(text)

    taxonomy = load_json("skills.json")
    roles = load_json("roles.json")
    resources = load_json("learning-resources.json")
    aliases = taxonomy.get("aliases", {})

    requirements, target_label = resolve_requirements(args, roles)
    detected = extract_skills(text, taxonomy)
    gap = analyse_gap([d["skill"] for d in detected], requirements, aliases, text)

    report = {
        "target": target_label,
        "gap": gap,
        "roadmap": build_roadmap(gap["missing"], resources, aliases),
        "detected_skills": detected,
    }

    if args.format == "markdown":
        print(render_markdown(report))
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
