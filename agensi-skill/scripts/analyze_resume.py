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
        "meteor",
        "microcontrollers",
        "microservices",
        "mobile development",
        "mongodb",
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
        "nlp",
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
        "powershell",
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
        "rest apis",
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
        "ai": "artificial intelligence",
        "algo": "algorithms",
        "be": "backend",
        "cv": "computer vision",
        "db": "database",
        "dl": "deep learning",
        "ds": "data structures",
        "fe": "frontend",
        "js": "javascript",
        "k8s": "kubernetes",
        "ml": "machine learning",
        "nlp": "natural language processing",
        "oop": "object oriented programming",
        "oops": "object oriented programming",
        "py": "python",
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
                "Deep Learning",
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
                "OOPS"
            ]
        },
        "gail": {
            "label": "GAIL (India) Limited internship (Energy)",
            "requirements": [
                "Python",
                "Data Analytics",
                "Industrial IoT",
                "Deep Learning",
                "OOPS"
            ]
        },
        "hdfc bank": {
            "label": "HDFC Bank internship (Banking)",
            "requirements": [
                "Java",
                "Spring Boot",
                "Microservices",
                "Deep Learning",
                "OOPS"
            ]
        },
        "nokia": {
            "label": "Nokia internship (Telecommunications)",
            "requirements": [
                "C++",
                "Network Programming",
                "5G Technology",
                "Deep Learning",
                "OOPS"
            ]
        },
        "wipro": {
            "label": "Wipro internship (IT Services)",
            "requirements": [
                "Java",
                "Python",
                "Cloud Computing",
                "Deep Learning",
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
                "Construction Management",
                "OOPS"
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
        "rest apis": 82,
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
        "rest apis": {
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

def mentions(text_lower: str, term: str) -> bool:
    """Whole-word test for a skill term inside text.

    Lookarounds are used rather than \\b so that terms ending in punctuation,
    such as 'c++' and 'c#', still match. A plain substring test would report
    'r' from 'docker' and 'sql' from 'postgresql'.
    """
    if not term:
        return False
    prefix = r"(?<!\w)" if term[0].isalnum() else ""
    suffix = r"(?!\w)" if term[-1].isalnum() else ""
    return re.search(prefix + re.escape(term) + suffix, text_lower) is not None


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
    return phrase_contains(ta, tb) or phrase_contains(tb, ta)


# --------------------------------------------------------------------------
# extraction
# --------------------------------------------------------------------------

PROFICIENCY_CUES = {
    "expert": ("expert", "expertise", "architected", "led development", "mastery"),
    "advanced": ("advanced", "extensive", "designed", "optimised", "optimized", "scaled"),
    "intermediate": ("proficient", "experienced", "built", "developed", "implemented"),
}


def infer_proficiency(text_lower: str, skill: str) -> str:
    """Grade a skill from the words used near each mention."""
    best = "beginner"
    order = ["beginner", "intermediate", "advanced", "expert"]
    for match in re.finditer(re.escape(skill), text_lower):
        window = text_lower[max(0, match.start() - 120): match.end() + 120]
        for level, cues in PROFICIENCY_CUES.items():
            if any(cue in window for cue in cues) and order.index(level) > order.index(best):
                best = level
    return best


def extract_skills(text: str, taxonomy: dict) -> list:
    """Return the known skills the resume actually mentions."""
    text_lower = text.lower()
    results = []
    for category in ("technical", "soft", "languages"):
        for skill in taxonomy.get(category, []):
            if not mentions(text_lower, skill):
                continue
            results.append({
                "skill": skill,
                "category": category,
                "mentions": len(re.findall(re.escape(skill), text_lower)),
                "proficiency": infer_proficiency(text_lower, skill) if category == "technical" else "n/a",
            })
    results.sort(key=lambda r: (-r["mentions"], r["skill"]))
    return results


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


def requirement_met(requirement: str, candidate_skills: list, text_lower: str, aliases: dict) -> bool:
    """A requirement counts as met two ways.

    Either a skill recognised by the taxonomy matches it, or the requirement
    itself appears in the resume. The second path matters because a role may
    list something the taxonomy does not know ('REST APIs', 'Data
    Structures'); without it those could never be matched and every candidate
    would be told to learn them.
    """
    if any(skills_match(c, requirement, aliases) for c in candidate_skills):
        return True
    raw = " ".join(requirement.strip().lower().split())
    for base in {raw, normalise(requirement, aliases)}:
        if any(mentions(text_lower, variant) for variant in number_variants(base)):
            return True
    return False


def analyse_gap(candidate_skills: list, requirements: list, aliases: dict, resume_text: str = "") -> dict:
    text_lower = resume_text.lower()
    found, missing = [], []
    for requirement in requirements:
        if requirement_met(requirement, candidate_skills, text_lower, aliases):
            found.append(requirement)
        else:
            missing.append(requirement)
    total = len(requirements)
    return {
        "requirements_total": total,
        "matched": found,
        "missing": missing,
        "match_percentage": round(len(found) / total * 100, 1) if total else 0.0,
    }


def build_roadmap(missing: list, resources: dict, aliases: dict) -> list:
    """Order the missing skills by how often they are asked for, then attach resources."""
    demand = resources.get("_demand_rank", {})
    ordered = sorted(missing, key=lambda s: (-demand.get(normalise(s, aliases), 0), s.lower()))
    roadmap = []
    for index, skill in enumerate(ordered, start=1):
        key = normalise(skill, aliases)
        entry = resources.get("skills", {}).get(key, {})
        roadmap.append({
            "step": index,
            "skill": skill,
            "estimated_weeks": entry.get("weeks", 3),
            "why": entry.get("why", f"{skill} is listed in the target role's requirements."),
            "resources": entry.get("resources", []),
            "practice": entry.get("practice", f"Build and ship one small project that uses {skill} end to end."),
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
    lines += [f"- {s}" for s in gap["matched"]] or ["- _none yet_"]
    lines += ["", "## Gaps to close"]
    lines += [f"- {s}" for s in gap["missing"]] or ["- _none, you meet every listed requirement_"]

    if report["roadmap"]:
        lines += ["", "## Learning roadmap", ""]
        for step in report["roadmap"]:
            lines.append(f"### {step['step']}. {step['skill']} ({step['estimated_weeks']} weeks)")
            lines.append(f"{step['why']}")
            lines.append("")
            for res in step["resources"]:
                lines.append(f"- [{res['title']}]({res['url']}) - {res['provider']}")
            lines.append(f"- **Practice:** {step['practice']}")
            lines.append("")

    lines += ["", "## Skills detected in your resume", ""]
    for s in report["detected_skills"][:30]:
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
