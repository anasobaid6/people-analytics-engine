# People Analytics & Behavioral Intelligence Engine

A comprehensive Data Product designed to analyze the entire employee lifecycle, merging financial modeling, cohort analysis, biometric/performance EDA, and NLP sentiment analysis into one minimalist, interactive BI platform.

## Features
- **Cohort & Retention Analysis**: Skill acquisition velocity and burnout funnels.
- **TCO & ROI Calculator**: Financial modeling for employee depreciation vs upskilling.
- **Sentiment & NLP Analysis**: Correlating internal pulse survey texts with attrition rates.
- **Biometric & Performance EDA**: Linking physical wellness/work hours to KPIs.
- **Talent OSINT & Scoring**: Competitor salary scraping and flight-risk scoring.

## How to Run Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Generate the synthetic data:
   ```bash
   python generate_data.py
   ```
3. Run the Data Pipeline & SQL Modeling:
   ```bash
   python data_pipeline.py
   ```
4. Run the NLP Engine & Advanced Analytics:
   ```bash
   python nlp_engine.py
   ```
5. Launch the Streamlit Dashboard:
   ```bash
   streamlit run app.py
   ```
