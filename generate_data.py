import pandas as pd
import numpy as np
from faker import Faker
import datetime

def generate_people_analytics_data():
    print("Initializing Data Generation Engine...")
    fake = Faker()
    Faker.seed(42)
    np.random.seed(42)

    n_employees = 1000
    start_date = datetime.date(2021, 1, 1)
    end_date = datetime.date(2023, 12, 31)

    print(f"Targeting {n_employees} employees from {start_date} to {end_date}...")

    # ==========================================
    # 1. Base Employee Generation
    # ==========================================
    employees = []
    roles = ['Data Analyst', 'Data Engineer', 'Data Scientist', 'BI Developer', 'HR Analyst']
    
    for emp_id in range(1, n_employees + 1):
        hire_date = fake.date_between(start_date=start_date, end_date=datetime.date(2023, 6, 1))
        role = np.random.choice(roles)
        
        # Base Hidden Attributes
        bics_aptitude = np.random.uniform(0.3, 1.0)
        calp_aptitude = np.random.uniform(0.3, 1.0)
        base_wellness = np.random.uniform(50, 100)
        ambition = np.random.uniform(0.4, 1.0) # Drives hours worked
        
        base_salary = np.random.normal(85000, 15000)
        
        employees.append({
            'Employee_ID': emp_id,
            'Name': fake.name(),
            'Job_Role': role,
            'Hire_Date': hire_date,
            'Base_Salary': base_salary,
            'bics_aptitude': bics_aptitude,
            'calp_aptitude': calp_aptitude,
            'base_wellness': base_wellness,
            'ambition': ambition
        })

    df_emp = pd.DataFrame(employees)

    # ==========================================
    # 2. Learning Cohorts Generation
    # ==========================================
    print("Simulating Learning Cohorts...")
    modules = []
    for emp_id, row in df_emp.iterrows():
        n_modules = np.random.randint(1, 6) # Each takes 1-5 modules
        
        for _ in range(n_modules):
            category = np.random.choice(['BICS', 'CALP'])
            if category == 'BICS':
                module_name = np.random.choice(['Conflict Resolution', 'Active Listening', 'Stakeholder Management', 'Empathy in Tech', 'Cross-functional Comms'])
                mastery = min(100, max(0, np.random.normal(row['bics_aptitude'] * 100, 10)))
            else:
                module_name = np.random.choice(['Advanced SQL', 'Python for Data Science', 'Machine Learning Models', 'Data Pipeline Architecture', 'Cloud Data Warehousing'])
                mastery = min(100, max(0, np.random.normal(row['calp_aptitude'] * 100, 10)))
                
            time_spent = np.random.normal(25, 8)
            modules.append({
                'Employee_ID': row['Employee_ID'],
                'Module_Name': module_name,
                'Module_Category': category,
                'Time_Spent_Hours': round(time_spent, 1),
                'Skill_Mastery_Level': round(mastery, 1)
            })
            
    df_learning = pd.DataFrame(modules)

    # Compute average mastery per employee to influence performance
    mastery_pivot = df_learning.groupby(['Employee_ID', 'Module_Category'])['Skill_Mastery_Level'].mean().unstack(fill_value=50).reset_index()
    if 'BICS' not in mastery_pivot.columns: mastery_pivot['BICS'] = 50
    if 'CALP' not in mastery_pivot.columns: mastery_pivot['CALP'] = 50
    
    df_emp = df_emp.merge(mastery_pivot, on='Employee_ID', how='left').rename(columns={'BICS': 'avg_bics', 'CALP': 'avg_calp'})
    df_emp['avg_bics'] = df_emp['avg_bics'].fillna(50)
    df_emp['avg_calp'] = df_emp['avg_calp'].fillna(50)

    # ==========================================
    # 3. Time Series / Pulse Surveys & Attrition
    # ==========================================
    print("Simulating Pulse Surveys and Attrition (Month by Month)...")
    surveys = []
    core_updates = []

    positive_texts = ["Love the team culture here.", "Great work-life balance.", "Feeling highly productive and supported.", "Management is very understanding.", "Excited about the projects I'm working on!", "The training modules have been incredibly helpful."]
    neutral_texts = ["Things are okay.", "Standard month, nothing special.", "Work is fine.", "A bit busy but manageable.", "No complaints."]
    burnout_texts = ["I am completely exhausted.", "Working way too many hours, feeling burnt out.", "The workload is unsustainable.", "I don't have time for my family anymore.", "Physical wellness is at an all-time low."]
    toxic_texts = ["Management is completely out of touch.", "Toxic team environment.", "No salary growth despite working long hours.", "I feel undervalued and ignored.", "There is a severe lack of communication."]

    for index, row in df_emp.iterrows():
        emp_id = row['Employee_ID']
        current_date = row['Hire_Date']
        
        # We start month-by-month tracking at hire date
        wellness = row['base_wellness']
        salary = row['Base_Salary']
        
        sentiment_history = []
        total_hours = []
        total_kpi = []
        total_wellness = []
        
        attrited = False
        
        # Advance to the first day of the next month if hired mid-month
        if current_date.day != 1:
            if current_date.month == 12:
                current_date = datetime.date(current_date.year + 1, 1, 1)
            else:
                current_date = datetime.date(current_date.year, current_date.month + 1, 1)
        
        while current_date <= end_date:
            month = current_date.month
            
            # --- Performance & Wellness Mechanics ---
            # Ambition drives hours worked
            hours = np.random.normal(160 + (row['ambition'] * 45), 15)
            
            # Wellness degrades if hours > 185 consistently
            if hours > 185:
                wellness = max(10, wellness - np.random.uniform(2, 6))
            else:
                wellness = min(100, wellness + np.random.uniform(1, 3))
                
            total_hours.append(hours)
            total_wellness.append(wellness)
            
            # KPI Generation (High BICS + High Wellness -> High Sales/KPI)
            kpi_base = (row['avg_bics'] * 0.45 + wellness * 0.40 + row['avg_calp'] * 0.15)
            
            # Seasonal Trend: Late Q4 dip in productivity (Nov, Dec)
            if month in [11, 12]:
                kpi_base *= 0.80
                
            kpi = min(100, max(0, np.random.normal(kpi_base, 8)))
            total_kpi.append(kpi)
            
            # --- Salary Mechanics ---
            # Annual salary review in January
            if month == 1 and current_date.year > row['Hire_Date'].year:
                # Based on KPI, 60% chance of a good raise
                if kpi > 70 and np.random.rand() > 0.4:
                    salary *= np.random.uniform(1.04, 1.10)
                else:
                    salary *= np.random.uniform(1.00, 1.02) # Stagnant salary growth
                    
            # Check for stagnant salary growth if they've been here over a year
            salary_growth_stagnant = (salary / row['Base_Salary']) < 1.05 and (current_date.year - row['Hire_Date'].year) >= 1
            
            # --- Sentiment Mechanics ---
            sentiment_score = 65 # Base neutral-positive
            
            # 1. High hours + low salary growth = negative sentiment
            if hours > 185 and salary_growth_stagnant:
                sentiment_score -= 35
            
            # 2. General wellness impact
            if wellness < 60:
                sentiment_score -= 20
                
            # 3. High CALP + Low Wellness = Extreme negative sentiment
            if row['avg_calp'] > 80 and wellness < 55:
                sentiment_score -= 25 
                
            sentiment_score = min(100, max(0, np.random.normal(sentiment_score, 12)))
            sentiment_history.append(sentiment_score)
            
            # --- Pulse Survey Output ---
            # Issue survey every 3 months for realism
            if len(sentiment_history) % 3 == 0:
                if sentiment_score < 40:
                    text = np.random.choice(burnout_texts + toxic_texts)
                elif sentiment_score < 70:
                    text = np.random.choice(neutral_texts)
                else:
                    text = np.random.choice(positive_texts)
                    
                # We determine flight_risk based on multiple rules
                flight_risk = False
                
                # Rule A: High CALP + Low Wellness
                if row['avg_calp'] > 75 and wellness < 55:
                    flight_risk = True
                
                # Rule B: High hours + low salary growth
                if hours > 190 and salary_growth_stagnant:
                    flight_risk = True
                    
                # Rule C: 3 consecutive months of declining/low sentiment
                if len(sentiment_history) >= 3 and all(s < 45 for s in sentiment_history[-3:]):
                    flight_risk = True
                    
                attrition_prob = 0.02 # Base attrition
                if flight_risk:
                    attrition_prob = 0.25 # High chance if flagged
                    
                # Seasonal Trend: Higher attrition in Q1 (post-bonus)
                if month in [1, 2, 3] and flight_risk:
                    attrition_prob += 0.20
                    
                if np.random.rand() < attrition_prob:
                    attrited = True
                    
                surveys.append({
                    'Employee_ID': emp_id,
                    'Survey_Date': current_date.strftime('%Y-%m-%d'),
                    'Sentiment_Score': round(sentiment_score, 1),
                    'Raw_Text_Feedback': text,
                    'Attrition_Status': 'Left' if attrited else 'Stayed'
                })
                
                if attrited:
                    break
                
            # Increment month
            if month == 12:
                current_date = datetime.date(current_date.year + 1, 1, 1)
            else:
                current_date = datetime.date(current_date.year, month + 1, 1)

        # Update core summary for the employee
        core_updates.append({
            'Employee_ID': emp_id,
            'Final_Salary': round(salary, 2),
            'Avg_Physical_Wellness_Score': round(np.mean(total_wellness), 1) if total_wellness else round(row['base_wellness'], 1),
            'Avg_Hours_Worked_Per_Month': round(np.mean(total_hours), 1) if total_hours else 160,
            'Avg_KPI_Score': round(np.mean(total_kpi), 1) if total_kpi else 70,
            'Attrition_Status': 'Left' if attrited else 'Stayed'
        })

    print("Formatting and Exporting Datasets...")
    df_core_updates = pd.DataFrame(core_updates)
    df_employee_final = pd.merge(df_emp[['Employee_ID', 'Name', 'Job_Role', 'Hire_Date']], df_core_updates, on='Employee_ID')

    df_employee_final.to_csv('employee_core.csv', index=False)
    df_learning.to_csv('learning_cohorts.csv', index=False)
    pd.DataFrame(surveys).to_csv('pulse_surveys.csv', index=False)
    
    print("Generation Complete. Files Saved:")
    print("1. employee_core.csv")
    print("2. learning_cohorts.csv")
    print("3. pulse_surveys.csv")

if __name__ == "__main__":
    generate_people_analytics_data()
