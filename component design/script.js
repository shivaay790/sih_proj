// Course Roadmap Application
class CourseRoadmap {
    constructor() {
        this.steps = [];
        this.currentStep = 0;
        this.completedSteps = new Set();
        this.init();
    }

    init() {
        this.loadSampleData();
        this.setupEventListeners();
        this.renderRoadmap();
        this.updateProgress();
        this.loadProgress();
    }

    // Sample course data - Full Stack Web Development Roadmap
    loadSampleData() {
        this.steps = [
            {
                id: 1,
                title: "HTML Fundamentals",
                description: "Learn the building blocks of web development with HTML5 semantic elements, forms, and accessibility.",
                duration: "1-2 weeks",
                resources: [
                    "MDN HTML Documentation",
                    "HTML5 Semantic Elements Guide",
                    "Web Accessibility Guidelines",
                    "HTML Forms Best Practices"
                ],
                prerequisites: [],
                category: "Frontend Basics"
            },
            {
                id: 2,
                title: "CSS Styling & Layout",
                description: "Master CSS3 including Flexbox, Grid, animations, and responsive design principles.",
                duration: "2-3 weeks",
                resources: [
                    "CSS Grid Complete Guide",
                    "Flexbox Froggy Game",
                    "CSS Animations Tutorial",
                    "Responsive Design Patterns"
                ],
                prerequisites: [1],
                category: "Frontend Basics"
            },
            {
                id: 3,
                title: "JavaScript Fundamentals",
                description: "Learn core JavaScript concepts including ES6+, DOM manipulation, and asynchronous programming.",
                duration: "3-4 weeks",
                resources: [
                    "JavaScript.info Tutorial",
                    "MDN JavaScript Guide",
                    "ES6+ Features Reference",
                    "Async/Await Patterns"
                ],
                prerequisites: [1, 2],
                category: "Programming Logic"
            },
            {
                id: 4,
                title: "Version Control with Git",
                description: "Master Git workflows, branching strategies, and collaboration using GitHub.",
                duration: "1-2 weeks",
                resources: [
                    "Git Official Documentation",
                    "GitHub Learning Lab",
                    "Git Branching Strategies",
                    "Pull Request Best Practices"
                ],
                prerequisites: [],
                category: "Development Tools"
            },
            {
                id: 5,
                title: "React.js Framework",
                description: "Build dynamic user interfaces with React, including hooks, state management, and component architecture.",
                duration: "4-5 weeks",
                resources: [
                    "React Official Tutorial",
                    "React Hooks Guide",
                    "State Management Patterns",
                    "Component Design Principles"
                ],
                prerequisites: [3, 4],
                category: "Frontend Framework"
            },
            {
                id: 6,
                title: "Node.js & Express",
                description: "Create server-side applications with Node.js, Express framework, and RESTful API design.",
                duration: "3-4 weeks",
                resources: [
                    "Node.js Documentation",
                    "Express.js Guide",
                    "RESTful API Design",
                    "Middleware Patterns"
                ],
                prerequisites: [3, 4],
                category: "Backend Development"
            },
            {
                id: 7,
                title: "Database Design & SQL",
                description: "Learn database design principles, SQL queries, and database optimization techniques.",
                duration: "2-3 weeks",
                resources: [
                    "SQL Tutorial",
                    "Database Design Principles",
                    "Query Optimization Guide",
                    "NoSQL vs SQL Comparison"
                ],
                prerequisites: [6],
                category: "Database"
            },
            {
                id: 8,
                title: "Authentication & Security",
                description: "Implement secure authentication, authorization, and security best practices.",
                duration: "2-3 weeks",
                resources: [
                    "JWT Authentication Guide",
                    "OAuth 2.0 Tutorial",
                    "Security Best Practices",
                    "HTTPS Implementation"
                ],
                prerequisites: [5, 6, 7],
                category: "Security"
            },
            {
                id: 9,
                title: "Testing & Quality Assurance",
                description: "Write comprehensive tests using Jest, React Testing Library, and implement CI/CD pipelines.",
                duration: "2-3 weeks",
                resources: [
                    "Jest Testing Framework",
                    "React Testing Library",
                    "CI/CD with GitHub Actions",
                    "Test-Driven Development"
                ],
                prerequisites: [5, 6],
                category: "Testing"
            },
            {
                id: 10,
                title: "Deployment & DevOps",
                description: "Deploy applications to cloud platforms and implement monitoring and logging.",
                duration: "2-3 weeks",
                resources: [
                    "AWS/Heroku Deployment Guide",
                    "Docker Containerization",
                    "Monitoring with Sentry",
                    "Performance Optimization"
                ],
                prerequisites: [8, 9],
                category: "DevOps"
            }
        ];
    }

    setupEventListeners() {
        // Reset button
        document.getElementById('reset-btn').addEventListener('click', () => {
            this.resetProgress();
        });

        // Export button
        document.getElementById('export-btn').addEventListener('click', () => {
            this.exportProgress();
        });

        // Modal close
        document.getElementById('modal-close').addEventListener('click', () => {
            this.closeModal();
        });

        // Mark complete button
        document.getElementById('mark-complete').addEventListener('click', () => {
            this.markCurrentStepComplete();
        });

        // Close modal on outside click
        document.getElementById('step-modal').addEventListener('click', (e) => {
            if (e.target.id === 'step-modal') {
                this.closeModal();
            }
        });

        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeModal();
            }
        });
    }

    renderRoadmap() {
        const roadmap = document.getElementById('roadmap');
        roadmap.innerHTML = '';

        this.steps.forEach((step, index) => {
            const stepElement = this.createStepElement(step, index);
            roadmap.appendChild(stepElement);
        });

        // Update total count
        document.getElementById('total-count').textContent = this.steps.length;
    }

    createStepElement(step, index) {
        const stepDiv = document.createElement('div');
        stepDiv.className = 'step';
        stepDiv.dataset.stepId = step.id;

        // Determine step status
        let status = 'pending';
        let statusText = 'Pending';
        let statusIcon = 'fas fa-clock';

        if (this.completedSteps.has(step.id)) {
            status = 'completed';
            statusText = 'Completed';
            statusIcon = 'fas fa-check-circle';
        } else if (index === this.currentStep) {
            status = 'current';
            statusText = 'Current';
            statusIcon = 'fas fa-play-circle';
        }

        stepDiv.classList.add(status);

        // Check if prerequisites are met
        const prerequisitesMet = step.prerequisites.every(prereq => 
            this.completedSteps.has(prereq)
        );

        if (!prerequisitesMet && status === 'pending') {
            stepDiv.classList.add('locked');
        }

        stepDiv.innerHTML = `
            <div class="step-card" onclick="roadmapApp.showStepDetails(${step.id})">
                <div class="step-header">
                    <div class="step-number">${step.id}</div>
                    <div class="step-status ${status}">
                        <i class="${statusIcon}"></i>
                        <span>${statusText}</span>
                    </div>
                </div>
                <h3 class="step-title">${step.title}</h3>
                <p class="step-description">${step.description}</p>
                <div class="step-meta">
                    <div class="meta-item">
                        <i class="fas fa-clock"></i>
                        <span>${step.duration}</span>
                    </div>
                    <div class="meta-item">
                        <i class="fas fa-tag"></i>
                        <span>${step.category}</span>
                    </div>
                    <div class="meta-item">
                        <i class="fas fa-book"></i>
                        <span>${step.resources.length} resources</span>
                    </div>
                </div>
            </div>
        `;

        return stepDiv;
    }

    showStepDetails(stepId) {
        const step = this.steps.find(s => s.id === stepId);
        if (!step) return;

        // Check if prerequisites are met
        const prerequisitesMet = step.prerequisites.every(prereq => 
            this.completedSteps.has(prereq)
        );

        if (!prerequisitesMet && !this.completedSteps.has(stepId)) {
            this.showPrerequisitesAlert(step);
            return;
        }

        // Populate modal
        document.getElementById('modal-title').textContent = step.title;
        document.getElementById('modal-description').textContent = step.description;
        document.getElementById('modal-duration').textContent = step.duration;

        // Populate resources
        const resourcesList = document.getElementById('modal-resources');
        resourcesList.innerHTML = '';
        step.resources.forEach(resource => {
            const li = document.createElement('li');
            li.textContent = resource;
            resourcesList.appendChild(li);
        });

        // Update mark complete button
        const markCompleteBtn = document.getElementById('mark-complete');
        if (this.completedSteps.has(stepId)) {
            markCompleteBtn.innerHTML = '<i class="fas fa-check"></i> Already Completed';
            markCompleteBtn.disabled = true;
            markCompleteBtn.classList.add('completed');
        } else {
            markCompleteBtn.innerHTML = '<i class="fas fa-check"></i> Mark as Complete';
            markCompleteBtn.disabled = false;
            markCompleteBtn.classList.remove('completed');
        }

        // Store current step for completion
        this.currentStepForModal = stepId;

        // Show modal
        document.getElementById('step-modal').classList.add('show');
    }

    showPrerequisitesAlert(step) {
        const prerequisiteSteps = step.prerequisites
            .map(prereqId => this.steps.find(s => s.id === prereqId))
            .filter(Boolean);

        const prerequisiteTitles = prerequisiteSteps.map(s => s.title).join(', ');
        
        alert(`Please complete the following prerequisites first: ${prerequisiteTitles}`);
    }

    markCurrentStepComplete() {
        if (!this.currentStepForModal) return;

        const stepId = this.currentStepForModal;
        this.completedSteps.add(stepId);

        // Update current step to next available step
        this.updateCurrentStep();

        // Save progress
        this.saveProgress();

        // Re-render roadmap
        this.renderRoadmap();
        this.updateProgress();

        // Close modal
        this.closeModal();

        // Show completion animation
        this.showCompletionAnimation(stepId);
    }

    updateCurrentStep() {
        // Find the next incomplete step
        for (let i = 0; i < this.steps.length; i++) {
            const step = this.steps[i];
            if (!this.completedSteps.has(step.id)) {
                // Check if prerequisites are met
                const prerequisitesMet = step.prerequisites.every(prereq => 
                    this.completedSteps.has(prereq)
                );
                if (prerequisitesMet) {
                    this.currentStep = i;
                    return;
                }
            }
        }
        // If all steps are completed or no next step available
        this.currentStep = this.steps.length;
    }

    showCompletionAnimation(stepId) {
        const stepElement = document.querySelector(`[data-step-id="${stepId}"]`);
        if (stepElement) {
            stepElement.classList.add('completed');
            
            // Add celebration effect
            const celebration = document.createElement('div');
            celebration.className = 'celebration';
            celebration.innerHTML = '🎉';
            celebration.style.cssText = `
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                font-size: 2rem;
                z-index: 1000;
                pointer-events: none;
                animation: celebrate 1s ease-out forwards;
            `;
            
            stepElement.appendChild(celebration);
            
            setTimeout(() => {
                celebration.remove();
            }, 1000);
        }
    }

    updateProgress() {
        const completedCount = this.completedSteps.size;
        const totalCount = this.steps.length;
        const percentage = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

        // Update progress display
        document.getElementById('completed-count').textContent = completedCount;
        document.getElementById('progress-percentage').textContent = `${percentage}%`;

        // Update progress bar
        const progressFill = document.getElementById('progress-fill');
        progressFill.style.width = `${percentage}%`;

        // Add completion message if all steps are done
        if (completedCount === totalCount) {
            this.showCompletionMessage();
        }
    }

    showCompletionMessage() {
        const message = document.createElement('div');
        message.className = 'completion-message';
        message.innerHTML = `
            <div style="
                background: linear-gradient(135deg, #48bb78, #38a169);
                color: white;
                padding: 20px;
                border-radius: 15px;
                text-align: center;
                margin: 20px 0;
                box-shadow: 0 10px 25px rgba(72, 187, 120, 0.3);
            ">
                <h3 style="margin: 0 0 10px 0; font-size: 1.5rem;">
                    🎉 Congratulations! 🎉
                </h3>
                <p style="margin: 0; font-size: 1.1rem;">
                    You've completed the entire course roadmap!
                </p>
            </div>
        `;
        
        const roadmap = document.getElementById('roadmap');
        roadmap.appendChild(message);
    }

    resetProgress() {
        if (confirm('Are you sure you want to reset all progress? This action cannot be undone.')) {
            this.completedSteps.clear();
            this.currentStep = 0;
            this.saveProgress();
            this.renderRoadmap();
            this.updateProgress();
            
            // Remove completion message if it exists
            const completionMessage = document.querySelector('.completion-message');
            if (completionMessage) {
                completionMessage.remove();
            }
        }
    }

    exportProgress() {
        const progressData = {
            completedSteps: Array.from(this.completedSteps),
            currentStep: this.currentStep,
            totalSteps: this.steps.length,
            completionPercentage: Math.round((this.completedSteps.size / this.steps.length) * 100),
            exportDate: new Date().toISOString()
        };

        const dataStr = JSON.stringify(progressData, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        
        const link = document.createElement('a');
        link.href = URL.createObjectURL(dataBlob);
        link.download = `course-progress-${new Date().toISOString().split('T')[0]}.json`;
        link.click();
    }

    closeModal() {
        document.getElementById('step-modal').classList.remove('show');
        this.currentStepForModal = null;
    }

    saveProgress() {
        const progressData = {
            completedSteps: Array.from(this.completedSteps),
            currentStep: this.currentStep
        };
        localStorage.setItem('courseRoadmapProgress', JSON.stringify(progressData));
    }

    loadProgress() {
        const savedProgress = localStorage.getItem('courseRoadmapProgress');
        if (savedProgress) {
            try {
                const progressData = JSON.parse(savedProgress);
                this.completedSteps = new Set(progressData.completedSteps || []);
                this.currentStep = progressData.currentStep || 0;
                this.updateCurrentStep();
                this.renderRoadmap();
                this.updateProgress();
            } catch (error) {
                console.error('Error loading progress:', error);
            }
        }
    }
}

// Add celebration animation CSS
const celebrationCSS = `
@keyframes celebrate {
    0% {
        transform: translate(-50%, -50%) scale(0);
        opacity: 1;
    }
    50% {
        transform: translate(-50%, -50%) scale(1.2);
        opacity: 1;
    }
    100% {
        transform: translate(-50%, -50%) scale(1);
        opacity: 0;
    }
}
`;

// Inject celebration CSS
const style = document.createElement('style');
style.textContent = celebrationCSS;
document.head.appendChild(style);

// Initialize the application
let roadmapApp;
document.addEventListener('DOMContentLoaded', () => {
    roadmapApp = new CourseRoadmap();
});

// Add some additional utility functions
window.roadmapApp = {
    showStepDetails: (stepId) => roadmapApp.showStepDetails(stepId)
};
