// Shared JSON Schema for Roadmap Data
// This schema must be used by both backend and frontend

export const ROADMAP_SCHEMA = {
  roadmapTitle: "string",
  generatedAt: "ISO timestamp", 
  company: {
    name: "string",
    requirements: ["string"]
  },
  candidate: {
    name: "string", 
    skills: ["string"]
  },
  recommendations: [
    {
      id: "number",
      rank: "number", 
      title: "string",
      description: "string",
      duration: "string",
      category: "string",
      relevance: "number",
      resources: [
        {
          title: "string",
          provider: "string", 
          url: "string",
          type: "string" // "course", "tutorial", "documentation"
        }
      ],
      tags: ["string"],
      prerequisites: ["string"]
    }
  ],
  summary: "string",
  totalSteps: "number"
};

// Example of the expected data structure
export const EXAMPLE_ROADMAP_DATA = {
  roadmapTitle: "Google Internship Skill Development Roadmap",
  generatedAt: "2024-01-15T10:30:00Z",
  company: {
    name: "Google",
    requirements: ["Python", "Machine Learning", "Data Structures"]
  },
  candidate: {
    name: "Resume Uploader",
    skills: ["JavaScript", "React"]
  },
  recommendations: [
    {
      id: 1,
      rank: 1,
      title: "Python Fundamentals",
      description: "Learn Python programming basics to meet Google requirements",
      duration: "2-4 weeks",
      category: "Programming",
      relevance: 0.95,
      resources: [
        {
          title: "Python for Beginners",
          provider: "Coursera",
          url: "https://coursera.org/python-basics",
          type: "course"
        },
        {
          title: "Python Documentation",
          provider: "Python.org",
          url: "https://docs.python.org",
          type: "documentation"
        }
      ],
      tags: ["Beginner", "Programming", "Python"],
      prerequisites: []
    },
    {
      id: 2,
      rank: 2,
      title: "Machine Learning Basics",
      description: "Introduction to machine learning concepts and algorithms",
      duration: "3-5 weeks", 
      category: "Data Science",
      relevance: 0.88,
      resources: [
        {
          title: "ML Course by Andrew Ng",
          provider: "Stanford",
          url: "https://coursera.org/ml-course",
          type: "course"
        }
      ],
      tags: ["Intermediate", "Machine Learning", "AI"],
      prerequisites: ["Python Fundamentals"]
    }
  ],
  summary: "Complete 2 skills to meet Google requirements",
  totalSteps: 2
};
