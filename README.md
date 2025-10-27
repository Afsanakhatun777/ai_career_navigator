# ai_career_navigator

Resume Parser - Skill & Experience Extractor

A Streamlit-based Resume Parser and Skill Analyzer that automatically extracts key information (skills, experience, education, projects, etc.) from resumes and identifies skill gaps compared to current market trends.
It also detects your career domain based on your skillset and visualizes your alignment with market demand.

## Features

# Upload Resume (PDF or DOCX)
Upload your resume in .pdf or .docx format and the app will automatically extract all key information.

# Automatic Information Extraction
Name (via NLP)
Contact details (phone, email, address)
Education, Experience, Certifications, Projects
Extracted using pattern matching & keyword detection

# Skill Extraction
Uses spaCy and PhraseMatcher to identify skills from a master skill list
Detects domain-specific skills (e.g., Data Science, Web Development, Marketing, etc.)

# Domain Detection
Matches your extracted skills to predefined domain skill sets
Automatically determines your most relevant career domain

# Skill Gap Analysis
Compares your skills to market demand data (from market_skills_freq.pkl)
Identifies missing high-demand skills
Provides a list of skills you can learn to improve employability

# Interactive Visuals
Displays your skill strength and missing skills using Streamlit bar charts
Includes Google links to learn missing skills directly

# How It Works
Text Extraction
PDF → Extracted using PyMuPDF (fitz)

DOCX → Extracted using docx2txt

# Information Parsing
spaCy NLP model identifies entities like names and organizations
Regex extracts phone numbers, emails, and addresses
Keywords detect education, experience, certifications, and projects

# Skill Detection
PhraseMatcher matches words/phrases from master_skills.pkl
Removes duplicates and normalizes skill text

# Domain Detection
Compares resume skills with domain-specific skills from domain_skills.pkl
Chooses the domain with the highest overlap

#Skill Gap Analysis
Loads skill frequencies from market_skills_freq.pkl
Highlights missing high-demand skills

# Prioritizes skills based on market frequency

## File Requirements

File Name	Description
app.py	The main Streamlit app file (your code)
master_skills.pkl	Pickle file containing the global list of all skills
domain_skills.pkl	Pickle file mapping domains to their skill sets
market_skills_freq.pkl	Pickle file mapping skills to their market frequency

## Future Enhancements


Integrate LinkedIn API for live skill trends
Add resume scoring based on alignment
Generate personalized learning roadmaps

## Tech Stack
Frontend/UI: Streamlit
Backend/NLP: spaCy, Regex
Data Handling: pandas, pickle
Visualization: Streamlit Charts
File Parsing: PyMuPDF, docx2txt
