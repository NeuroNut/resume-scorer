import pandas as pd
import ast
import os
import pypdf
from docx import Document

def clean_list_text(text):
    """
    Parses string representations of lists (e.g. "['Python', 'Java']") 
    into a clean comma-separated string.
    """
    if pd.isna(text):
        return ""
    try:
        # If it looks like a list, evaluate it
        if str(text).strip().startswith('['):
            items = ast.literal_eval(text)
            # Filter out None or empty strings
            items = [str(i) for i in items if i and i != 'N/A']
            return ", ".join(items)
        return str(text)
    except:
        return str(text)

def load_resumes_from_csv(filepath):
    """
    Reads the Resume CSV and constructs a single text string for each candidate.
    """
    if not os.path.exists(filepath):
        return []

    df = pd.read_csv(filepath)
    
    # Relevant columns based on your snippet
    cols_to_combine = [
        'career_objective', 'skills', 'educational_institution_name', 
        'degree_names', 'major_field_of_studies', 'professional_company_names', 
        'positions', 'responsibilities'
    ]
    
    processed_resumes = []
    
    for _, row in df.iterrows():
        full_text_parts = []
        for col in cols_to_combine:
            if col in df.columns:
                val = clean_list_text(row[col])
                if val and val.lower() != 'n/a':
                    full_text_parts.append(val)
        
        # Identify name/ID (using index if no name column exists)
        candidate_id = f"Resume #{_ + 1}" 
        
        processed_resumes.append({
            'id': candidate_id,
            'text': " ".join(full_text_parts),
            'raw_data': row.to_dict() # Keep original data for display
        })
        
    return processed_resumes

def load_jds_from_csv(filepath):
    """
    Reads the Job Description CSV (3 columns: ID, Title, Description).
    """
    if not os.path.exists(filepath):
        return []

    # Assuming no header, or specific header structure. 
    # We use iloc to be safe if column names vary.
    df = pd.read_csv(filepath)
    
    jds = []
    for _, row in df.iterrows():
        # Assuming column 0 is ID, 1 is Title, 2 is Description
        jds.append({
            'id': str(row.iloc[0]),
            'title': str(row.iloc[1]),
            'description': str(row.iloc[2])
        })
    return jds

def parse_uploaded_resume(filepath, filename):
    """
    Extracts text from uploaded PDF or DOCX files.
    """
    ext = filename.rsplit('.', 1)[1].lower()
    text = ""
    
    try:
        if ext == 'pdf':
            reader = pypdf.PdfReader(filepath)
            for page in reader.pages:
                text += page.extract_text() + " "
        elif ext in ['docx', 'doc']:
            doc = Document(filepath)
            for para in doc.paragraphs:
                text += para.text + " "
        elif ext == 'txt':
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
                
        return {"id": filename, "text": text, "raw_data": {"filename": filename}}
    except Exception as e:
        print(f"Error parsing {filename}: {e}")
        return None
