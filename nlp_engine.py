import pandas as pd
import sqlite3
from textblob import TextBlob
import numpy as np

def run_nlp_and_advanced_analytics():
    print("Step 3: Initializing Advanced Analytics & NLP Engine...")
    
    db_path = "analytics_engine.db"
    
    try:
        conn = sqlite3.connect(db_path)
    except Exception as e:
        print(f"Database connection failed: {e}")
        return
        
    print("Fetching Pulse Surveys for NLP processing...")
    df_surveys = pd.read_sql_query("SELECT * FROM pulse_surveys", conn)
    
    print("Running TextBlob Sentiment Analysis (This might take a moment)...")
    
    # Define a helper function to calculate polarity (-1 to 1) and map to a 0-100 scale for consistency
    def get_sentiment(text):
        try:
            polarity = TextBlob(str(text)).sentiment.polarity
            # Polarity is between -1 (negative) and 1 (positive).
            # Convert to 0 - 100 scale: (polarity + 1) * 50
            return round((polarity + 1) * 50, 1)
        except:
            return 50.0
            
    df_surveys['NLP_Sentiment_Score'] = df_surveys['Raw_Text_Feedback'].apply(get_sentiment)
    
    print("Saving NLP processed surveys back to the database as 'pulse_surveys_nlp'...")
    df_surveys.to_sql("pulse_surveys_nlp", conn, if_exists="replace", index=False)
    
    # TCO & ROI Aggregations are best calculated in the Streamlit frontend dynamically based on user input for hourly rates,
    # but we can generate the Mock OSINT Dataset here.
    
    print("Generating Mock Talent OSINT (Competitor Market Salaries) Dataset...")
    roles = ['Data Analyst', 'Data Engineer', 'Data Scientist', 'BI Developer', 'HR Analyst']
    
    osint_data = []
    
    for role in roles:
        # Base realistic market salaries for 2024 tech landscape
        if role == 'Data Scientist':
            avg_salary = 135000
        elif role == 'Data Engineer':
            avg_salary = 125000
        elif role == 'BI Developer':
            avg_salary = 95000
        elif role == 'Data Analyst':
            avg_salary = 85000
        else: # HR Analyst
            avg_salary = 75000
            
        osint_data.append({
            'Job_Role': role,
            'Market_Avg_Salary': avg_salary,
            'Market_Max_Salary': avg_salary + 35000,
            'Market_Min_Salary': avg_salary - 20000,
            'Talent_Demand_Score': round(np.random.uniform(6.5, 9.8), 1), # Out of 10
            'Average_Signing_Bonus': round(np.random.uniform(5000, 20000), 0)
        })
        
    df_osint = pd.DataFrame(osint_data)
    
    print("Saving Market OSINT Data to SQLite...")
    df_osint.to_sql("market_osint", conn, if_exists="replace", index=False)
    
    print("Advanced Analytics & NLP Engine Complete!")
    conn.close()

if __name__ == "__main__":
    run_nlp_and_advanced_analytics()
