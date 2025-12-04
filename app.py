import os
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from ranking_model import ResumeScorer
from data_loader import load_resumes_from_csv, load_jds_from_csv, parse_uploaded_resume

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
DATA_FOLDER = 'data'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Model
scorer = ResumeScorer()

# Load Datasets (Global cache)
RESUME_CSV_PATH = os.path.join(DATA_FOLDER, 'resume_data - resume_data.csv')
JD_CSV_PATH = os.path.join(DATA_FOLDER, 'job_title_des - job_title_des.csv')

# Global storage for simplicity (in production, use a database)
DATASET_RESUMES = []
DATASET_JDS = []

def reload_data():
    global DATASET_RESUMES, DATASET_JDS
    DATASET_RESUMES = load_resumes_from_csv(RESUME_CSV_PATH)
    DATASET_JDS = load_jds_from_csv(JD_CSV_PATH)

# Load data on startup
reload_data()

@app.route('/')
def index():
    # Pass limited data for selection dropdowns
    return render_template('index.html', jds=DATASET_JDS, resumes=DATASET_RESUMES[:20]) 

@app.route('/score_dataset', methods=['POST'])
def score_dataset():
    selected_jd_id = request.form.get('jd_id')
    selected_resume_ids = request.form.getlist('resume_ids')

    # Find the full text for selected JD
    jd_text = ""
    jd_title = "Selected Job"
    for job in DATASET_JDS:
        if job['id'] == selected_jd_id:
            jd_text = job['description']
            jd_title = job['title']
            break
    
    # Filter selected resumes
    target_resumes = [r for r in DATASET_RESUMES if r['id'] in selected_resume_ids]
    
    results = scorer.rank_resumes(jd_text, target_resumes)
    
    return render_template('results.html', results=results, job_title=jd_title)

@app.route('/score_upload', methods=['POST'])
def score_upload():
    job_text = request.form.get('job_text')
    uploaded_files = request.files.getlist('resume_files')
    
    parsed_resumes = []
    
    for file in uploaded_files:
        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            # Parse the file
            parsed = parse_uploaded_resume(filepath, filename)
            if parsed:
                parsed_resumes.append(parsed)
            
            # Clean up
            os.remove(filepath)

    results = scorer.rank_resumes(job_text, parsed_resumes)
    
    return render_template('results.html', results=results, job_title="Custom Job Description")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
