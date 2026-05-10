# Fact-Check Agent

A lightweight AI-assisted fact-checking web application built using Streamlit.

The application allows users to upload PDF documents and automatically extracts factual claims, numerical statements, percentages, dates, and statistics for verification using live web search.

The project was developed as part of a Product Management Trainee assessment focused on AI-powered analytics and verification systems.

---

# Features

* Upload PDF documents
* Extract factual and statistical claims
* Detect:

  * percentages
  * years/dates
  * financial figures
  * numerical statements
* Verify claims using live web search
* Display:

  * extracted claim
  * supporting evidence/snippet
  * verification status
  * confidence score
* Color-coded verification badges
* Clean and responsive Streamlit interface
* Lightweight and beginner-friendly implementation

---

# Tech Stack

Frontend:

* Streamlit

Backend:

* Python

Libraries Used:

* pdfplumber
* pandas
* regex (re)
* duckduckgo-search

Deployment:

* Streamlit Cloud

---

# Project Structure

```bash
fact-check-agent/
│
├── app.py
├── requirements.txt
├── README.md
```

---

# How It Works

1. User uploads a PDF document
2. Text is extracted using pdfplumber
3. Claims are identified using regex patterns
4. DuckDuckGo web search retrieves related evidence
5. Claims are compared against web snippets
6. Results are classified as:

   * Verified
   * Inaccurate
   * False

---

# Installation

Clone the repository:

```bash
git clone https://github.com/your-username/fact-check-agent.git
```

Move into the project folder:

```bash
cd fact-check-agent
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

---

# Example Workflow

* Upload a PDF report
* System extracts claims such as:

  * “Global AI adoption reached 65% in 2024.”
* The app searches the web for related evidence
* Results are displayed with verification status and confidence score

---


# Future Improvements

* Advanced NLP-based claim extraction
* Better semantic verification
* Multi-source evidence comparison
* OCR support for scanned PDFs
* AI-powered hallucination detection
* Exportable fact-check reports

---

# Author

Harsh Rajput

---

# License

This project is for educational and assessment purposes.
