import os
import re
import spacy
import json

# Optional GitHub import - only if PyGithub is installed
try:
    from github import Github, GithubException, Auth
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False
    print("⚠️  PyGithub not available. GitHub integration will be disabled.")
    # Create dummy classes to avoid errors
    class Github:
        pass
    class GithubException(Exception):
        pass
    class Auth:
        class Token:
            def __init__(self, token):
                pass

# --- SETUP: Load the spaCy NLP model ---
try:
    nlp = spacy.load('en_core_web_sm')
except OSError:
    print("Spacy model 'en_core_web_sm' not found. Please run 'python -m spacy download en_core_web_sm'")
    exit()

# --- HELPER FUNCTION for parsing dependency files ---
def parse_dependencies(file_name, file_content):
    """Parses known dependency files to extract libraries."""
    dependencies = set()
    if file_name == 'requirements.txt':
        lines = file_content.splitlines()
        for line in lines:
            if line and not line.strip().startswith('#'):
                dependencies.add(line.strip().split('==')[0].split('>')[0].split('<')[0])
    elif file_name == 'package.json':
        try:
            data = json.loads(file_content)
            for dep_section in ['dependencies', 'devDependencies']:
                if dep_section in data:
                    for package in data[dep_section]:
                        dependencies.add(package)
        except json.JSONDecodeError:
            pass
    return dependencies

# --- MODULE 1: GITHUB PROFILE ANALYZER (ENHANCED WITH FILE STRUCTURE) ---
def analyze_github_profile(github_url, github_token=None):
    """
    Performs a deep analysis of a GitHub profile, inspecting files and file structure.
    """
    if not GITHUB_AVAILABLE:
        print("⚠️  GitHub integration not available. Install PyGithub to enable this feature.")
        return None
    
    profile_data = {'projects': [], 'skills': set()}
    try:
        username = github_url.strip('/').split('/')[-1]
        if not username:
            print("Error: Could not extract a valid username from the GitHub URL.")
            return None
        
        auth = Auth.Token(github_token) if github_token else None
        g = Github(auth=auth)
        user = g.get_user(username)

        profile_data['name'] = user.name
        profile_data['bio'] = user.bio
        
        repos = user.get_repos(sort='updated', direction='desc')
        project_count = 0
        
        files_to_inspect = ['README.md', 'requirements.txt', 'package.json', 'Dockerfile']
        
        for repo in repos:
            if not repo.fork and project_count < 6:
                project = {
                    'name': repo.name,
                    'description': repo.description or "No description provided.",
                    'url': repo.html_url,
                    'language': repo.language,
                    'tags': repo.get_topics(),
                    'deep_analysis': {
                        'readme_content': None,
                        'dependencies': set(),
                        'file_structure': [] # NEW: To store informative file paths
                    }
                }
                
                # --- Analysis 1: Inspect Key Files ---
                for file_path in files_to_inspect:
                    try:
                        file_content_obj = repo.get_contents(file_path)
                        decoded_content = file_content_obj.decoded_content.decode('utf-8', errors='ignore')
                        if file_path == 'README.md':
                            project['deep_analysis']['readme_content'] = decoded_content
                        else:
                            deps = parse_dependencies(file_path, decoded_content)
                            project['deep_analysis']['dependencies'].update(deps)
                    except GithubException:
                        continue # File not found, which is normal
                
                # --- Analysis 2: Analyze File Structure ---
                try:
                    tree = repo.get_git_tree(repo.default_branch, recursive=True).tree
                    interesting_extensions = ['.py', '.js', '.ts', '.java', '.go', '.html', '.css', '.scss', '.sql', '.md', '.ipynb']
                    interesting_filenames = ['dockerfile', 'docker-compose.yml', 'webpack.config.js', 'tsconfig.json']
                    
                    filtered_files = []
                    for element in tree:
                        if element.type == 'blob': # Ensure it's a file
                            path_lower = element.path.lower()
                            filename = os.path.basename(path_lower)
                            
                            # Add file if its name or extension is interesting, and it's not in a noisy directory
                            if (filename in interesting_filenames or any(path_lower.endswith(ext) for ext in interesting_extensions)) and \
                               'node_modules/' not in path_lower and '__pycache__/' not in path_lower:
                                filtered_files.append(element.path)

                    project['deep_analysis']['file_structure'] = filtered_files[:30] # Limit to 30 for conciseness
                except GithubException as e:
                    if e.status != 404: # 404 can happen on empty repos, which is fine
                        print(f"Warning: Could not get file tree for {repo.name}. Status: {e.status}")

                profile_data['projects'].append(project)
                
                if repo.language: profile_data['skills'].add(repo.language)
                for topic in repo.get_topics(): profile_data['skills'].add(topic.lower())
                profile_data['skills'].update(project['deep_analysis']['dependencies'])
                
                project_count += 1
                
        return profile_data

    except GithubException as e:
        print(f"Error fetching GitHub data (status {e.status}): {e.data.get('message', 'Please check URL/token.')}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while processing the GitHub profile: {e}")
        return None

# --- MODULE 2 & MAIN ORCHESTRATOR (No changes needed) ---
def parse_unstructured_text(text):
    parsed_data = {}
    email_regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'; phone_regex = r'(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'
    email = re.search(email_regex, text); phone = re.search(phone_regex, text)
    if email: parsed_data['email'] = email.group(0)
    if phone: parsed_data['phone'] = phone.group(0)
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == 'PERSON' and 'name' not in parsed_data and len(ent.text.split()) > 1: parsed_data['name'] = ent.text
    parsed_data['raw_text_input'] = text
    return parsed_data

def aggregate_candidate_information(github_url, personal_text, github_token=None):
    print("--- Starting Deep Information Aggregation ---")
    candidate_profile = parse_unstructured_text(personal_text)
    print("\n[SUCCESS] Parsed Personal Text Data.")
    github_data = analyze_github_profile(github_url, github_token)
    if github_data:
        print("[SUCCESS] Fetched and Deeply Analyzed GitHub Profile Data.")
        if 'name' not in candidate_profile and github_data.get('name'): candidate_profile['name'] = github_data['name']
        for project in github_data.get('projects', []):
            project['deep_analysis']['dependencies'] = list(project['deep_analysis']['dependencies'])
        candidate_profile['projects'] = github_data.get('projects', [])
        candidate_profile['skills'] = sorted(list(github_data.get('skills', [])))
        candidate_profile['summary_base'] = github_data.get('bio', '')
    print("\n--- Aggregation Complete ---")
    return candidate_profile

# --- EXAMPLE USAGE ---
if __name__ == '__main__':
    # Use GitHub token only from environment; do not hard-code secrets.
    GITHUB_PAT = os.environ.get("GITHUB_TOKEN")
    if not GITHUB_PAT:
        print("Warning: GITHUB_TOKEN environment variable not set. Running with lower API rate limits.")

    # 2. The candidate's public GitHub profile URL.
    # Using a profile with good 'topics' on repos like Sarah Drasner's is a great test case.
    github_profile_url = "https://github.com/example"
    
    # 3. The candidate's unstructured personal information and experience.
    unstructured_personal_info = """
    I co-authored a research paper on predicting pre-eclampsia using machine learning, where I evaluated multiple ML models 
    following PRISMA guidelines. I built a compact CNN-based hand recognition model that achieved 95% validation accuracy in 
    classifying gestures. I developed super-resolution models using GANs, Transformers, and CNNs to upscale low-resolution images 
    while preserving fine details. I also worked on a virtual try-on system (E2E-Fashion) using IDM-VTON for realistic garment 
    synthesis and built a garment prediction pipeline for high-fidelity reconstruction.
    """
    
    final_profile = aggregate_candidate_information(
        github_url=github_profile_url,
        personal_text=unstructured_personal_info,
        github_token=GITHUB_PAT
    )
    
    print("\n--- Final Structured Candidate Profile (with File Structure Analysis) ---")
    # Truncate long READMEs for cleaner printing
    for project in final_profile.get('projects', []):
        if project.get('deep_analysis', {}).get('readme_content'):
            project['deep_analysis']['readme_content'] = project['deep_analysis']['readme_content'][:200] + "..."
            
    print(json.dumps(final_profile, indent=2))
