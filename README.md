# AI Hiring Intelligence Dashboard

An end-to-end AI-powered candidate evaluation system that automates resume screening and enables data-driven hiring decisions using an explainable AI approach.

---

## Overview

The AI Hiring Intelligence Dashboard is designed to streamline the recruitment process by intelligently evaluating candidate resumes against job descriptions.

Instead of manual screening, the system provides structured insights including candidate ranking, match scores, and hiring recommendations, enabling faster and more consistent decision-making.

---

## Key Features

- PDF Resume Parsing  
  Upload resumes in real-world format and automatically extract text for processing.

- Job Description-Based Matching  
  Compares resumes directly with job requirements using keyword-driven logic.

- Candidate Scoring System  
  Generates a match score based on relevance between resume content and job description.

- Explainable Evaluation  
  Identifies strengths (matched skills) and gaps (missing requirements) for each candidate.

- Automated Ranking  
  Ranks candidates from best fit to least suitable based on scoring.

- Interactive Dashboard  
  Provides a clean interface with visual insights, score indicators, and structured outputs.

- Export Functionality  
  Allows downloading evaluation results for further analysis.

---

## Tech Stack

- Python – Core logic and processing  
- Streamlit – Interactive user interface  
- Pandas – Data handling and analysis  
- PyPDF2 – PDF parsing and text extraction  
- Regex and NLP techniques – Keyword extraction and matching  

---

## How It Works

1. Input the job description  
2. Upload candidate resumes in PDF format  
3. Extract and preprocess text data  
4. Match resume content against job description keywords  
5. Calculate a relevance score  
6. Identify strengths and gaps  
7. Rank candidates and generate recommendations  

---

## Output

The system generates the following outputs for each candidate:

- Match score (percentage)  
- Strengths (aligned skills and keywords)  
- Gaps (missing or weak areas)  
- Recommendation category:
  - Strong Fit  
  - Moderate Fit  
  - Not Recommended  

---

## Why This Project Stands Out

- Focuses on a real-world hiring use case  
- Implements an explainable evaluation system instead of black-box models  
- Combines UI, data processing, and decision logic into a single workflow  
- Designed to be scalable for integration with advanced AI models and enterprise systems  

---

## Future Improvements

- Integration with large language models for deeper semantic evaluation  
- Advanced NLP techniques such as TF-IDF or embeddings  
- OCR support for scanned resumes  
- Integration with applicant tracking systems (ATS)  
- Role-based skill weighting and intelligent scoring  

---

## Author

Raghav Vats  
B.Tech Data Science | AI and MLOps Enthusiast  

---

## License

This project is open for learning and demonstration purposes.
