import streamlit as st
import pdfplumber
import re
import pandas as pd
from duckduckgo_search import DDGS
from difflib import SequenceMatcher

# --- UI CONFIGURATION ---
st.set_page_config(page_title="Fact-Check Agent", page_icon="", layout="wide")

# Custom CSS for a professional look
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stBadge { font-size: 1.2rem; }
    .status-verified { color: #155724; background-color: #d4edda; padding: 5px; border-radius: 5px; font-weight: bold; }
    .status-inaccurate { color: #856404; background-color: #fff3cd; padding: 5px; border-radius: 5px; font-weight: bold; }
    .status-false { color: #721c24; background-color: #f8d7da; padding: 5px; border-radius: 5px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- CORE FUNCTIONS ---

def extract_text_from_pdf(uploaded_file):
    """Extracts text from an uploaded PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + " "
        return text.strip()
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None

def detect_claims(text):
    """
    Uses Regex to find sentences containing:
    - Percentages (e.g., 50%)
    - Dates (e.g., 2023, March 12)
    - Currency/Financials (e.g., $10 billion)
    - Large numbers/Statistics
    """
    # Split text into sentences (basic logic)
    sentences = re.split(r'(?<=[.!?]) +', text)
    
    # Patterns for factual/numerical claims
    patterns = [
        r'\d+%',                                  # Percentages
        r'\$\d+(?:\.\d+)?\s*(?:million|billion|trillion)?', # Currency
        r'\b(?:19|20)\d{2}\b',                    # Years
        r'\b\d+(?:,\d{3})*(?:\.\d+)?\b'           # General large numbers
    ]
    
    detected_claims = []
    seen = set()
    
    for sentence in sentences:
        sentence = sentence.strip().replace('\n', ' ')
        if len(sentence) < 20: continue # Skip fragments
        
        for pattern in patterns:
            if re.search(pattern, sentence):
                if sentence not in seen:
                    detected_claims.append(sentence)
                    seen.add(sentence)
                break
    
    return detected_claims[:10] # Limit to top 10 for performance

def verify_claim(claim):
    """Searches the web and compares results to the claim."""
    try:
        with DDGS() as ddgs:
            # Clean claim for better search results
            search_query = claim[:150] 
            results = list(ddgs.text(search_query, max_results=3))
            
            if not results:
                return "False", "No matching evidence found online.", 0
            
            best_evidence = results[0]['body']
            source_url = results[0]['href']
            
            # Simple matching logic
            # 1. Check if numbers in claim exist in evidence
            claim_numbers = set(re.findall(r'\d+', claim))
            evidence_numbers = set(re.findall(r'\d+', best_evidence))
            
            common_numbers = claim_numbers.intersection(evidence_numbers)
            similarity = SequenceMatcher(None, claim.lower(), best_evidence.lower()).ratio()
            
            # Logic for Status
            if len(common_numbers) > 0 and similarity > 0.3:
                status = "Verified"
                score = min(int(similarity * 100) + 40, 100)
            elif len(common_numbers) == 0 and similarity > 0.2:
                status = "Inaccurate"
                score = 40
            else:
                status = "False"
                score = 20
                
            return status, f"{best_evidence[:200]}... (Source: {source_url})", score

    except Exception as e:
        return "Error", f"Search failed: {str(e)}", 0

# --- UI LAYOUT ---

def main():
    st.title(" Fact-Check Agent")
    st.markdown("Automated Fact-Checking for PDF documents using Live Web Search.")
    
    st.sidebar.header("About")
    st.sidebar.info(
        "This agent extracts numerical and statistical claims from your PDF "
        "and verifies them against live web data using DuckDuckGo."
    )
    
    uploaded_file = st.file_uploader("Upload a PDF Document", type="pdf")

    if uploaded_file is not None:
        with st.spinner(" Extracting text and detecting claims..."):
            raw_text = extract_text_from_pdf(uploaded_file)
            
            if not raw_text:
                st.warning("Could not extract text from this PDF. It might be a scanned image or empty.")
                return

            claims = detect_claims(raw_text)

        if not claims:
            st.info("No clear numerical or factual claims detected in the document.")
        else:
            st.subheader(f"Found {len(claims)} key claims. Verifying...")
            
            results_data = []
            
            progress_bar = st.progress(0)
            for i, claim in enumerate(claims):
                status, evidence, score = verify_claim(claim)
                results_data.append({
                    "Claim": claim,
                    "Status": status,
                    "Evidence": evidence,
                    "Confidence": f"{score}%"
                })
                progress_bar.progress((i + 1) / len(claims))

            # Display Results
            df = pd.DataFrame(results_data)
            
            for index, row in df.iterrows():
                with st.expander(f"Claim {index+1}: {row['Status']}", expanded=True):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"**Claim:** {row['Claim']}")
                        st.markdown(f"**Evidence:** {row['Evidence']}")
                    
                    with col2:
                        if row['Status'] == "Verified":
                            st.markdown(f'<p class="status-verified"> {row["Status"]}</p>', unsafe_allow_html=True)
                        elif row['Status'] == "Inaccurate":
                            st.markdown(f'<p class="status-inaccurate"> {row["Status"]}</p>', unsafe_allow_html=True)
                        else:
                            st.markdown(f'<p class="status-false"> {row["Status"]}</p>', unsafe_allow_html=True)
                        
                        st.metric("Confidence Score", row['Confidence'])

            st.success("Verification Complete!")
            
            # Option to download report
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Download Report as CSV", csv, "fact_check_report.csv", "text/csv")

if __name__ == "__main__":
    main()