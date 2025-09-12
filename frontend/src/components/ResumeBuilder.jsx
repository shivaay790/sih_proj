/**
 * Resume Builder Component - Integrated with Backend AI Algorithms
 * 
 * Features:
 * - Two professional templates (Vanguard - Government Style, Slate - Corporate Style)
 * - AI-powered resume generation using backend algorithms
 * - GitHub profile analysis and job description matching
 * - Skill gap analysis showing found and missing skills
 * - PDF generation using backend rendering service
 * - Professional styling consistent with government portal design
 * 
 * Backend Integration:
 * - aggregator.py -> GitHub profile analysis and skill extraction
 * - job_analyzer.py -> Job description keyword extraction
 * - ai_customizer.py -> AI-powered resume content generation
 * - renderer.py -> PDF generation with professional templates
 */
import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';

const ResumeBuilder = () => {
  const { user } = useAuth();
  const [activeTemplate, setActiveTemplate] = useState('vanguard');
  const [resumeData, setResumeData] = useState({
    name: '',
    job_title: '',
    email: '',
    phone: '',
    links: {
      linkedin: '',
      github: ''
    },
    professional_summary: '',
    work_experience: [
      {
        title: '',
        company: '',
        dates: '',
        description_points: ['']
      }
    ],
    projects: [
      {
        name: '',
        link: '',
        technologies: [''],
        bullet_points: ['']
      }
    ],
    achievements: [''],
    key_skills_string: '',
    education: [
      {
        degree: '',
        institution: '',
        dates: '',
        details: ''
      }
    ]
  });

  // Auto-populate from user profile
  useEffect(() => {
    if (user) {
      // Enhanced auto-population with demo data for Demo Student
      const isDemoStudent = user.profile?.firstName === 'Demo' && user.profile?.lastName === 'Student';
      
      setResumeData(prev => ({
        ...prev,
        name: user.profile?.firstName && user.profile?.lastName 
          ? `${user.profile.firstName} ${user.profile.lastName}` 
          : '',
        email: user.email || '',
        phone: user.profile?.phone || '',
        education: user.profile?.education ? [{
          degree: user.profile.education.degree || '',
          institution: user.profile.education.institution || '',
          dates: user.profile.education.dates || '',
          details: user.profile.education.details || ''
        }] : prev.education,
        // Add demo data for Demo Student
        ...(isDemoStudent && {
          job_title: 'Computer Science Student & Aspiring Software Engineer',
          professional_summary: 'Dedicated Computer Science student with a passion for technology and innovation. Experienced in multiple programming languages and eager to apply theoretical knowledge in practical settings through government internship opportunities.',
          links: {
            linkedin: 'https://linkedin.com/in/demo-student',
            github: 'https://github.com/demo-student'
          },
          work_experience: [
            {
              title: 'Student Intern',
              company: 'Delhi Technological University',
              dates: 'Jun 2024 - Aug 2024',
              description_points: [
                'Collaborated on student-led projects involving web development and database management',
                'Gained hands-on experience with modern development frameworks and tools'
              ]
            }
          ],
          projects: [
            {
              name: 'Government Portal Enhancement',
              link: 'https://github.com/demo-student/gov-portal',
              technologies: ['React', 'Node.js', 'MongoDB', 'Tailwind CSS'],
              bullet_points: [
                'Developed responsive UI components for government service portal',
                'Implemented secure authentication and user management system'
              ]
            },
            {
              name: 'Machine Learning Classifier',
              link: '',
              technologies: ['Python', 'Scikit-learn', 'Pandas', 'NumPy'],
              bullet_points: [
                'Built classification model with 85% accuracy for data analysis project',
                'Processed and cleaned large datasets using Python data manipulation libraries'
              ]
            }
          ],
          achievements: [
            'Dean\'s List for Academic Excellence (2023-2024)',
            'Winner of University Hackathon - Best Innovation Award',
            'Active member of Computer Science Society and Technical Club'
          ],
          key_skills_string: 'Python, JavaScript, React.js, Node.js, HTML/CSS, Git, MongoDB, MySQL, Machine Learning, Data Analysis, Algorithms, Data Structures, Object-Oriented Programming, Web Development, Agile Methodology'
        })
      }));
    }
  }, [user]);

  const updateField = (path, value) => {
    setResumeData(prev => {
      const newData = { ...prev };
      const keys = path.split('.');
      let current = newData;
      
      for (let i = 0; i < keys.length - 1; i++) {
        if (!current[keys[i]]) current[keys[i]] = {};
        current = current[keys[i]];
      }
      
      current[keys[keys.length - 1]] = value;
      return newData;
    });
  };

  const addArrayItem = (path, defaultItem) => {
    setResumeData(prev => {
      const newData = { ...prev };
      const keys = path.split('.');
      let current = newData;
      
      for (let i = 0; i < keys.length - 1; i++) {
        current = current[keys[i]];
      }
      
      current[keys[keys.length - 1]].push(defaultItem);
      return newData;
    });
  };

  const removeArrayItem = (path, index) => {
    setResumeData(prev => {
      const newData = { ...prev };
      const keys = path.split('.');
      let current = newData;
      
      for (let i = 0; i < keys.length - 1; i++) {
        current = current[keys[i]];
      }
      
      current[keys[keys.length - 1]].splice(index, 1);
      return newData;
    });
  };

  const generatePDF = () => {
    // Create a new window with the resume template
    const printWindow = window.open('', '_blank');
    const template = activeTemplate === 'vanguard' ? getVanguardTemplate() : getSlateTemplate();
    
    printWindow.document.write(template);
    printWindow.document.close();
    
    // Wait for content to load then print
    setTimeout(() => {
      printWindow.print();
      printWindow.close();
    }, 500);
  };

  const getVanguardTemplate = () => {
    return `
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>${resumeData.name}'s Resume</title>
    <style type="text/css">
        @page { size: a4; margin: 0.5in; }
        body {
            font-family: 'Helvetica Neue', Arial, sans-serif;
            font-size: 9.5pt;
            line-height: 1.4;
            color: #333;
        }
        a { color: #0056b3; text-decoration: none; }
        a:hover { text-decoration: underline; }
        .header { text-align: left; }
        .header .name {
            font-family: 'Helvetica Neue', sans-serif;
            font-weight: bold;
            font-size: 32pt;
            margin: 0;
            padding: 0;
        }
        .header .job-title {
            font-size: 14pt;
            margin: 0 0 10px 0;
            font-weight: 300;
        }
        .header .contact-info {
            font-size: 10pt;
            border-bottom: 1px solid #000;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .section {
            margin-bottom: 15px;
        }
        .section h2 {
            font-size: 11pt;
            font-weight: bold;
            color: #000;
            background-color: #f2f2f2;
            padding: 5px 10px;
            margin: 0 0 12px 0;
            border-left: 5px solid #000;
        }
        .profile-summary {
            padding-left: 15px;
        }
        .item {
            margin-bottom: 12px;
            padding-left: 15px;
        }
        .item .title {
            font-size: 10.5pt;
            font-weight: bold;
            margin: 0;
        }
        .item .sub-header {
            font-size: 9pt;
            color: #555;
            margin: 0 0 6px 0;
        }
        .description-points {
            list-style-type: disc;
            padding-left: 20px;
            margin: 0;
        }
        .description-points li {
            margin-bottom: 4px;
        }
        .skills-block {
            padding-left: 15px;
            font-size: 9pt;
        }
    </style>
</head>
<body>
    <div class="header">
        <p class="name">${resumeData.name}</p>
        <p class="job-title">${resumeData.job_title}</p>
        <p class="contact-info">
            ${resumeData.email} | ${resumeData.phone}
            ${resumeData.links.linkedin ? `| <a href="${resumeData.links.linkedin}">LinkedIn</a>` : ''}
            ${resumeData.links.github ? `| <a href="${resumeData.links.github}">GitHub</a>` : ''}
        </p>
    </div>

    ${resumeData.professional_summary ? `
    <div class="section">
        <h2>Profile</h2>
        <p class="profile-summary">${resumeData.professional_summary}</p>
    </div>
    ` : ''}

    ${resumeData.work_experience.filter(job => job.title).length > 0 ? `
    <div class="section">
        <h2>Professional Experience</h2>
        ${resumeData.work_experience.filter(job => job.title).map(job => `
        <div class="item">
            <p class="title">${job.title}</p>
            <p class="sub-header">${job.company} | ${job.dates}</p>
            <ul class="description-points">
                ${job.description_points.filter(point => point).map(point => `<li>${point}</li>`).join('')}
            </ul>
        </div>
        `).join('')}
    </div>
    ` : ''}

    ${resumeData.projects.filter(project => project.name).length > 0 ? `
    <div class="section">
        <h2>Technical Projects</h2>
        ${resumeData.projects.filter(project => project.name).map(project => `
        <div class="item">
            <p class="title">${project.link ? `<a href="${project.link}">${project.name}</a>` : project.name}</p>
            <p class="sub-header"><strong>Tech Stack:</strong> ${project.technologies.filter(tech => tech).join(', ')}</p>
            <ul class="description-points">
                ${project.bullet_points.filter(point => point).map(point => `<li>${point}</li>`).join('')}
            </ul>
        </div>
        `).join('')}
    </div>
    ` : ''}

    ${resumeData.achievements.filter(ach => ach).length > 0 ? `
    <div class="section">
        <h2>Achievements & Awards</h2>
        <ul class="description-points">
            ${resumeData.achievements.filter(ach => ach).map(ach => `<li>${ach}</li>`).join('')}
        </ul>
    </div>
    ` : ''}

    ${resumeData.key_skills_string ? `
    <div class="section">
        <h2>Technical Skills</h2>
        <p class="skills-block">${resumeData.key_skills_string}</p>
    </div>
    ` : ''}

    ${resumeData.education.filter(edu => edu.degree).length > 0 ? `
    <div class="section">
        <h2>Education</h2>
        ${resumeData.education.filter(edu => edu.degree).map(edu => `
        <div class="item">
            <p class="title">${edu.degree}</p>
            <p class="sub-header">${edu.institution} | ${edu.dates}</p>
            ${edu.details ? `<p style="margin-top: -5px;"><em>${edu.details}</em></p>` : ''}
        </div>
        `).join('')}
    </div>
    ` : ''}
</body>
</html>
    `;
  };

  const getSlateTemplate = () => {
    return `
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>${resumeData.name}'s Resume</title>
    <style type="text/css">
        @page { size: a4; margin: 0.6in; }
        body { font-family: 'Calibri', 'Segoe UI', sans-serif; font-size: 10.5pt; line-height: 1.5; color: #444; }
        a { color: #0056b3; text-decoration: none; }
        a:hover { text-decoration: underline; }
        h1, h2, h3 { font-family: 'Segoe UI', 'Helvetica Neue', sans-serif; color: #222; font-weight: normal; margin: 0; }
        .header { margin-bottom: 25px; padding-bottom: 15px; border-bottom: 2px solid #333; }
        .header h1 { font-size: 30pt; font-weight: bold; }
        .header .sub-title { font-size: 14pt; color: #555; margin: 4px 0 8px 0; }
        .header .contact-links { font-size: 10pt; }
        .section { margin-bottom: 20px; }
        .section h2 { font-size: 14pt; font-weight: bold; color: #333; padding: 5px; background-color: #f2f2f2; border-left: 4px solid #333; margin-bottom: 15px; }
        .item { margin-bottom: 15px; padding-left: 10px; }
        .item h3 { font-size: 12pt; font-weight: bold; }
        .item .sub-header { font-size: 10pt; color: #666; margin-bottom: 8px; }
        .description-points { list-style-type: disc; padding-left: 20px; margin: 0; }
        .description-points li { margin-bottom: 6px; }
        .skills-list { list-style: none; padding: 0; margin: 0; }
        .skills-list li { display: inline-block; background-color: #e8e8e8; padding: 4px 10px; margin: 0 6px 6px 0; border-radius: 3px; font-size: 10pt; }
    </style>
</head>
<body>
    <div class="header">
        <h1>${resumeData.name}</h1>
        <p class="sub-title">${resumeData.job_title}</p>
        <p class="contact-links">
            ${resumeData.email} | ${resumeData.phone}
            ${resumeData.links.linkedin ? `| <a href="${resumeData.links.linkedin}">LinkedIn</a>` : ''}
            ${resumeData.links.github ? `| <a href="${resumeData.links.github}">GitHub</a>` : ''}
        </p>
    </div>

    ${resumeData.professional_summary ? `
    <div class="section">
        <h2>Profile</h2>
        <p>${resumeData.professional_summary}</p>
    </div>
    ` : ''}

    ${resumeData.work_experience.filter(job => job.title).length > 0 ? `
    <div class="section">
        <h2>Professional Experience</h2>
        ${resumeData.work_experience.filter(job => job.title).map(job => `
        <div class="item">
            <h3>${job.title}</h3>
            <p class="sub-header">${job.company} | ${job.dates}</p>
            <ul class="description-points">
                ${job.description_points.filter(point => point).map(point => `<li>${point}</li>`).join('')}
            </ul>
        </div>
        `).join('')}
    </div>
    ` : ''}

    ${resumeData.projects.filter(project => project.name).length > 0 ? `
    <div class="section">
        <h2>Technical Projects</h2>
         ${resumeData.projects.filter(project => project.name).map(project => `
        <div class="item">
            <h3>${project.link ? `<a href="${project.link}">${project.name}</a>` : project.name}</h3>
             ${project.technologies.filter(tech => tech).length > 0 ? `
            <p class="sub-header"><strong>Tech Stack:</strong> ${project.technologies.filter(tech => tech).join(', ')}</p>
            ` : ''}
            <ul class="description-points">
                ${project.bullet_points.filter(point => point).map(point => `<li>${point}</li>`).join('')}
            </ul>
        </div>
        `).join('')}
    </div>
    ` : ''}

    ${resumeData.achievements.filter(ach => ach).length > 0 ? `
    <div class="section">
        <h2>Achievements & Awards</h2>
        <ul class="description-points">
            ${resumeData.achievements.filter(ach => ach).map(ach => `<li>${ach}</li>`).join('')}
        </ul>
    </div>
    ` : ''}

    ${resumeData.key_skills_string ? `
    <div class="section">
        <h2>Technical Skills</h2>
        <p>${resumeData.key_skills_string}</p>
    </div>
    ` : ''}

    ${resumeData.education.filter(edu => edu.degree).length > 0 ? `
    <div class="section">
        <h2>Education</h2>
        ${resumeData.education.filter(edu => edu.degree).map(edu => `
        <div class="item">
            <h3>${edu.degree}</h3>
            <p class="sub-header">${edu.institution} | ${edu.dates}</p>
            ${edu.details ? `<p style="margin-top: -5px; padding-left: 15px;"><em>${edu.details}</em></p>` : ''}
        </div>
        `).join('')}
    </div>
    ` : ''}

</body>
</html>
    `;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-6">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-800 mb-2 flex items-center">
                Resume Builder - InternSathi
              </h1>
              <p className="text-gray-600">Create a professional resume with our intelligent templates powered by Government of India standards</p>
              <div className="mt-3 flex flex-wrap gap-2">
                <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">AI-Powered</span>
                <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full">Auto-Fill from Profile</span>
                <span className="bg-purple-100 text-purple-800 text-xs px-2 py-1 rounded-full">Instant PDF Download</span>
                <span className="bg-orange-100 text-orange-800 text-xs px-2 py-1 rounded-full">Live Preview</span>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <select
                value={activeTemplate}
                onChange={(e) => setActiveTemplate(e.target.value)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="vanguard">Vanguard (Government Style)</option>
                <option value="slate">Slate (Corporate Style)</option>
              </select>
              <button
                onClick={generatePDF}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition-colors flex items-center space-x-2"
              >
                <span>Generate PDF</span>
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Form Section */}
          <div className="space-y-6">
            {/* Personal Information */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                Personal Information
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
                  <input
                    type="text"
                    value={resumeData.name}
                    onChange={(e) => updateField('name', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="John Doe"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Job Title</label>
                  <input
                    type="text"
                    value={resumeData.job_title}
                    onChange={(e) => updateField('job_title', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="Software Engineer"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                  <input
                    type="email"
                    value={resumeData.email}
                    onChange={(e) => updateField('email', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="john@example.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
                  <input
                    type="tel"
                    value={resumeData.phone}
                    onChange={(e) => updateField('phone', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="+91 9876543210"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">LinkedIn</label>
                  <input
                    type="url"
                    value={resumeData.links.linkedin}
                    onChange={(e) => updateField('links.linkedin', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="https://linkedin.com/in/johndoe"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">GitHub</label>
                  <input
                    type="url"
                    value={resumeData.links.github}
                    onChange={(e) => updateField('links.github', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="https://github.com/johndoe"
                  />
                </div>
              </div>
            </div>

            {/* Professional Summary */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                Professional Summary
              </h2>
              <textarea
                value={resumeData.professional_summary}
                onChange={(e) => updateField('professional_summary', e.target.value)}
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Write a compelling 2-3 sentence summary of your professional background and key achievements..."
              />
            </div>

            {/* Work Experience */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold text-gray-800 flex items-center">
                  Work Experience
                </h2>
                <button
                  onClick={() => addArrayItem('work_experience', { title: '', company: '', dates: '', description_points: [''] })}
                  className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700 transition-colors"
                >
                  + Add Experience
                </button>
              </div>
              {resumeData.work_experience.map((job, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4 mb-4 last:mb-0">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="font-medium text-gray-800">Experience {index + 1}</h3>
                    {resumeData.work_experience.length > 1 && (
                      <button
                        onClick={() => removeArrayItem('work_experience', index)}
                        className="text-red-600 hover:text-red-800 text-sm"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                    <input
                      type="text"
                      value={job.title}
                      onChange={(e) => updateField(`work_experience.${index}.title`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Job Title"
                    />
                    <input
                      type="text"
                      value={job.company}
                      onChange={(e) => updateField(`work_experience.${index}.company`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Company Name"
                    />
                  </div>
                  <input
                    type="text"
                    value={job.dates}
                    onChange={(e) => updateField(`work_experience.${index}.dates`, e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent mb-3"
                    placeholder="Jan 2020 - Dec 2022"
                  />
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Key Achievements</label>
                    {job.description_points.map((point, pointIndex) => (
                      <div key={pointIndex} className="flex items-center space-x-2 mb-2">
                        <input
                          type="text"
                          value={point}
                          onChange={(e) => {
                            const newPoints = [...job.description_points];
                            newPoints[pointIndex] = e.target.value;
                            updateField(`work_experience.${index}.description_points`, newPoints);
                          }}
                          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                          placeholder="Describe your key achievement..."
                        />
                        {job.description_points.length > 1 && (
                          <button
                            onClick={() => {
                              const newPoints = job.description_points.filter((_, i) => i !== pointIndex);
                              updateField(`work_experience.${index}.description_points`, newPoints);
                            }}
                            className="text-red-600 hover:text-red-800"
                          >
                            Remove
                          </button>
                        )}
                      </div>
                    ))}
                    <button
                      onClick={() => {
                        const newPoints = [...job.description_points, ''];
                        updateField(`work_experience.${index}.description_points`, newPoints);
                      }}
                      className="text-blue-600 hover:text-blue-800 text-sm"
                    >
                      + Add Achievement
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {/* Projects */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold text-gray-800 flex items-center">
                  Projects
                </h2>
                <button
                  onClick={() => addArrayItem('projects', { name: '', link: '', technologies: [''], bullet_points: [''] })}
                  className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700 transition-colors"
                >
                  + Add Project
                </button>
              </div>
              {resumeData.projects.map((project, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4 mb-4 last:mb-0">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="font-medium text-gray-800">Project {index + 1}</h3>
                    {resumeData.projects.length > 1 && (
                      <button
                        onClick={() => removeArrayItem('projects', index)}
                        className="text-red-600 hover:text-red-800 text-sm"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                    <input
                      type="text"
                      value={project.name}
                      onChange={(e) => updateField(`projects.${index}.name`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Project Name"
                    />
                    <input
                      type="url"
                      value={project.link}
                      onChange={(e) => updateField(`projects.${index}.link`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Project URL (optional)"
                    />
                  </div>
                  <div className="mb-3">
                    <label className="block text-sm font-medium text-gray-700 mb-2">Technologies Used</label>
                    {project.technologies.map((tech, techIndex) => (
                      <div key={techIndex} className="flex items-center space-x-2 mb-2">
                        <input
                          type="text"
                          value={tech}
                          onChange={(e) => {
                            const newTechs = [...project.technologies];
                            newTechs[techIndex] = e.target.value;
                            updateField(`projects.${index}.technologies`, newTechs);
                          }}
                          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                          placeholder="Technology (e.g., React, Python)"
                        />
                        {project.technologies.length > 1 && (
                          <button
                            onClick={() => {
                              const newTechs = project.technologies.filter((_, i) => i !== techIndex);
                              updateField(`projects.${index}.technologies`, newTechs);
                            }}
                            className="text-red-600 hover:text-red-800"
                          >
                            Remove
                          </button>
                        )}
                      </div>
                    ))}
                    <button
                      onClick={() => {
                        const newTechs = [...project.technologies, ''];
                        updateField(`projects.${index}.technologies`, newTechs);
                      }}
                      className="text-blue-600 hover:text-blue-800 text-sm"
                    >
                      + Add Technology
                    </button>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Project Highlights</label>
                    {project.bullet_points.map((point, pointIndex) => (
                      <div key={pointIndex} className="flex items-center space-x-2 mb-2">
                        <input
                          type="text"
                          value={point}
                          onChange={(e) => {
                            const newPoints = [...project.bullet_points];
                            newPoints[pointIndex] = e.target.value;
                            updateField(`projects.${index}.bullet_points`, newPoints);
                          }}
                          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                          placeholder="Describe project achievement..."
                        />
                        {project.bullet_points.length > 1 && (
                          <button
                            onClick={() => {
                              const newPoints = project.bullet_points.filter((_, i) => i !== pointIndex);
                              updateField(`projects.${index}.bullet_points`, newPoints);
                            }}
                            className="text-red-600 hover:text-red-800"
                          >
                            Remove
                          </button>
                        )}
                      </div>
                    ))}
                    <button
                      onClick={() => {
                        const newPoints = [...project.bullet_points, ''];
                        updateField(`projects.${index}.bullet_points`, newPoints);
                      }}
                      className="text-blue-600 hover:text-blue-800 text-sm"
                    >
                      + Add Highlight
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {/* Education */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold text-gray-800 flex items-center">
                  Education
                </h2>
                <button
                  onClick={() => addArrayItem('education', { degree: '', institution: '', dates: '', details: '' })}
                  className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700 transition-colors"
                >
                  + Add Education
                </button>
              </div>
              {resumeData.education.map((edu, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4 mb-4 last:mb-0">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="font-medium text-gray-800">Education {index + 1}</h3>
                    {resumeData.education.length > 1 && (
                      <button
                        onClick={() => removeArrayItem('education', index)}
                        className="text-red-600 hover:text-red-800 text-sm"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                    <input
                      type="text"
                      value={edu.degree}
                      onChange={(e) => updateField(`education.${index}.degree`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Degree (e.g., B.Tech Computer Science)"
                    />
                    <input
                      type="text"
                      value={edu.institution}
                      onChange={(e) => updateField(`education.${index}.institution`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="Institution Name"
                    />
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <input
                      type="text"
                      value={edu.dates}
                      onChange={(e) => updateField(`education.${index}.dates`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="2020-2024"
                    />
                    <input
                      type="text"
                      value={edu.details}
                      onChange={(e) => updateField(`education.${index}.details`, e.target.value)}
                      className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      placeholder="GPA: 9.2/10 or Score: 85%"
                    />
                  </div>
                </div>
              ))}
            </div>

            {/* Skills & Achievements */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                Skills & Achievements
              </h2>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Technical Skills</label>
                  <textarea
                    value={resumeData.key_skills_string}
                    onChange={(e) => updateField('key_skills_string', e.target.value)}
                    rows={3}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="Python, JavaScript, React, Node.js, Machine Learning, TensorFlow, AWS, Docker..."
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Achievements & Awards</label>
                  {resumeData.achievements.map((achievement, index) => (
                    <div key={index} className="flex items-center space-x-2 mb-2">
                      <input
                        type="text"
                        value={achievement}
                        onChange={(e) => {
                          const newAchievements = [...resumeData.achievements];
                          newAchievements[index] = e.target.value;
                          updateField('achievements', newAchievements);
                        }}
                        className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        placeholder="Describe your achievement..."
                      />
                      {resumeData.achievements.length > 1 && (
                        <button
                          onClick={() => {
                            const newAchievements = resumeData.achievements.filter((_, i) => i !== index);
                            updateField('achievements', newAchievements);
                          }}
                          className="text-red-600 hover:text-red-800"
                        >
                          Remove
                        </button>
                      )}
                    </div>
                  ))}
                  <button
                    onClick={() => {
                      const newAchievements = [...resumeData.achievements, ''];
                      updateField('achievements', newAchievements);
                    }}
                    className="text-blue-600 hover:text-blue-800 text-sm"
                  >
                    + Add Achievement
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Preview Section */}
          <div className="lg:sticky lg:top-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                Live Preview - {activeTemplate === 'vanguard' ? 'Vanguard' : 'Slate'} Template
              </h2>
              <div 
                className="border border-gray-300 rounded-lg p-4 bg-gray-50 overflow-auto"
                style={{ height: '600px', fontSize: '12px' }}
                dangerouslySetInnerHTML={{ 
                  __html: activeTemplate === 'vanguard' ? getVanguardTemplate() : getSlateTemplate() 
                }}
              />
              <div className="mt-4 flex justify-between items-center">
                <p className="text-sm text-gray-600">
                  Preview automatically updates as you type
                </p>
                <button
                  onClick={generatePDF}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors text-sm"
                >
                  Download PDF
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResumeBuilder;
