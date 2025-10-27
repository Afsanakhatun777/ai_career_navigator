
import streamlit as st
import fitz  # PyMuPDF for PDFs
import docx2txt  # for DOCX
import re
import spacy
from spacy.matcher import PhraseMatcher
import pickle



# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Load master skills from pickle file
with open("master_skills.pkl", "rb") as f:
    master_skills = pickle.load(f)

with open("domain_skills.pkl", "rb") as f:
    domain_skills = pickle.load(f)


# Extract raw text from uploaded resume
def extract_text_from_file(uploaded_file):
    if uploaded_file.name.endswith('.pdf'):
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        return " ".join([page.get_text() for page in doc])
    elif uploaded_file.name.endswith('.docx'):
        return docx2txt.process(uploaded_file)
    else:
        return ""
    

    
# Main information extraction function
def extract_information(text):
    doc = nlp(text)
    info = {
        "Name": "",
        "Contact": {
            "Phone": [],
            "Email": [],
            "Address": ""
        },
        "Education": [],
        "Experience": [],
        "Skills": [],
        "Certifications": [],
        "Projects": []
    }



    # Extract Name
    # Extract Name: try spaCy NER first
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            info["Name"] = ent.text
            break




    # Extract contact info
    info["Contact"]["Phone"] = re.findall(r'\+?\d[\d\-\s]{8,}\d', text)
    info["Contact"]["Email"] = re.findall(r'[\w\.-]+@[\w\.-]+', text)

    # Guess address from lines that look like locations
    for line in text.split("\n"):
        if any(x in line for x in ["Delhi", "New Delhi", "Nagar", "Road", "Sector", "Street", "Lane", "Block"]):
            info["Contact"]["Address"] = line.strip()
            break
 
 # skill matching using PhraseMatcher
    
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    patterns = [nlp.make_doc(skill) for skill in master_skills]
    matcher.add("SKILLS", patterns)

    matches = matcher(doc)
    info["Skills"] = sorted(set(doc[start:end].text.lower() for match_id, start, end in matches))

    # Keyword-based sections
    def extract_by_keywords(text, keywords):
        return [line.strip() for line in text.split('\n') if any(kw in line.lower() for kw in keywords)]

    info["Education"] = extract_by_keywords(text, ["bachelor", "master", "b.sc", "m.sc", "mba", "btech", "b.e", "mtech", "university", "college"])
    info["Experience"] = extract_by_keywords(text, ["experience", "worked", "employment", "company", "intern", "organization"])
    info["Certifications"] = extract_by_keywords(text, ["certified", "certification", "course", "certifications"])
    info["Projects"] = extract_by_keywords(text, ["project", "developed", "built", "created"])

    return info

def detect_resume_domain(user_skills, domain_skills):
    max_overlap = 0
    selected_domain = None
    for domain, skills in domain_skills.items():
        overlap = len(set(user_skills).intersection(skills))
        if overlap > max_overlap:
            max_overlap = overlap
            selected_domain = domain
    return selected_domain



# Skill gap analysis function
def skill_gap_analysis(user_skills, market_skills_freq):
    user_skill_set = set(user_skills)
    market_skill_set = set(market_skills_freq.keys())
    
    missing_skills = market_skill_set - user_skill_set
    
    # Prioritize by market frequency
    prioritized_gaps = sorted([(skill, market_skills_freq[skill]) for skill in missing_skills], key=lambda x: x[1], reverse=True)
    return prioritized_gaps


# Streamlit UI
st.title("📄 Resume Parser - Skill & Experience Extractor")

uploaded_file = st.file_uploader("Upload your resume (PDF or DOCX)", type=["pdf", "docx"])

if uploaded_file is not None:
    with st.spinner("Parsing resume..."):
        text = extract_text_from_file(uploaded_file)

        # # 🔁 Fallback to OCR if initial extraction is empty
        # if not text.strip():
        #     st.warning("⚠️ No extractable text found. Trying OCR...")
        #     uploaded_file.seek(0)  # Reset file pointer for OCR
        #     text = extract_text_with_ocr(uploaded_file)
      
        # ✅ Proceed only if we got some text
        if text.strip():
            resume_data = extract_information(text)
            st.success("Resume parsed successfully!")
            st.balloons()

            # Display extracted info
            st.subheader("🔍 Extracted Information")
            st.markdown(f"**Name:** {resume_data['Name']}")
            st.markdown("**📞 Contact Details:**")
            st.write("Phone:", resume_data["Contact"]["Phone"])
            st.write("Email:", resume_data["Contact"]["Email"])
            st.write("Address:", resume_data["Contact"]["Address"])

            st.markdown("**💼 Skills:**")
            st.write(resume_data["Skills"])

            st.markdown("**🎓 Education:**")
            st.write(resume_data["Education"])

            st.markdown("**👨‍💻 Experience:**")
            st.write(resume_data["Experience"])

            st.markdown("**📜 Certifications:**")
            st.write(resume_data["Certifications"])

            st.markdown("**🧪 Projects:**")
            st.write(resume_data["Projects"])



            # Inside Streamlit app (after parsing)
            st.subheader("Skill Gap Analysis")
            with open("market_skills_freq.pkl", "rb") as f:
                skill_frequency = pickle.load(f)
        

            detected_domain = detect_resume_domain(resume_data["Skills"], domain_skills)

            if detected_domain:
                st.markdown(f"**Detected Domain:** `{detected_domain.title()}`")
                # 🎯 Step 1: Match user skills to market frequencies
            

                # Filter the market skill frequency based on domain
                relevant_market_skills = {
                    skill: freq for skill, freq in skill_frequency.items()
                    if skill in domain_skills[detected_domain]
                }

                user_skills = resume_data["Skills"]
                matched_skills = {
                   skill: relevant_market_skills.get(skill, 0)
                   for skill in user_skills if skill in domain_skills[detected_domain]
        }       
                
                import pandas as pd
                df_skill_compare = pd.DataFrame.from_dict(matched_skills, orient="index", columns=["Market Demand"])
                df_skill_compare.index.name = "Skill"
                df_skill_compare.reset_index(inplace=True)

                st.subheader("✅ Your Skills vs Market Demand (Detected Domain)")
                st.bar_chart(df_skill_compare.set_index("Skill"))

            
        

                
                # Run skill gap analysis
                missing_skills = skill_gap_analysis(resume_data["Skills"], relevant_market_skills)
                df_missing = pd.DataFrame(missing_skills, columns=["Skill", "Market Demand"])
                st.subheader("📉 Missing High-Demand Skills")
                st.bar_chart(df_missing.set_index("Skill"))

                if missing_skills:
                    st.markdown("### Skills You Might Need to Learn:")
                    for skill, freq in missing_skills:
                        st.markdown(f"- {skill} _(demand: {freq})_ [Search course](https://www.google.com/search?q={skill}+course)")
                else:
                    st.success("No major skill gaps found — your resume is well-aligned with current market trends!")

            else:
                st.warning("⚠️ Could not detect the domain of your resume. Showing global skill gaps.")
                missing_skills = skill_gap_analysis(resume_data["Skills"], skill_frequency)



