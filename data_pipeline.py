import pandas as pd
import sqlite3
import os

def build_data_pipeline():
    print("Step 2: Initializing SQLite Data Pipeline...")
    
    db_path = "analytics_engine.db"
    
    # Remove existing DB if we are running this fresh
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Removed existing analytics_engine.db for a fresh build.")
        
    conn = sqlite3.connect(db_path)
    
    print("Loading CSVs into SQLite tables...")
    # Load CSVs
    try:
        df_core = pd.read_csv("employee_core.csv")
        df_learning = pd.read_csv("learning_cohorts.csv")
        df_surveys = pd.read_csv("pulse_surveys.csv")
    except FileNotFoundError as e:
        print(f"Error: {e}. Please ensure you have run generate_data.py first.")
        return
        
    # Write to SQL (SQLite automatically infers schema based on pandas dataframes, 
    # but we can enforce index=False and match the schema structure)
    df_core.to_sql("employee_core", conn, if_exists="replace", index=False)
    df_learning.to_sql("learning_cohorts", conn, if_exists="replace", index=False)
    df_surveys.to_sql("pulse_surveys", conn, if_exists="replace", index=False)
    
    print("Executing analytical SQL views for the Dashboard...")
    cursor = conn.cursor()
    
    # Create merged analytical view
    # We join Demographics (Core) with Cohort Averages and pulse survey attrition
    view_query = """
    CREATE VIEW vw_employee_master AS
    SELECT 
        c.Employee_ID, 
        c.Name, 
        c.Job_Role, 
        c.Hire_Date, 
        c.Final_Salary,
        c.Avg_Physical_Wellness_Score, 
        c.Avg_Hours_Worked_Per_Month, 
        c.Avg_KPI_Score, 
        c.Attrition_Status,
        COALESCE(SUM(l.Time_Spent_Hours), 0) AS Total_Training_Hours,
        COALESCE(AVG(CASE WHEN l.Module_Category = 'BICS' THEN l.Skill_Mastery_Level END), 50) as Avg_BICS_Mastery,
        COALESCE(AVG(CASE WHEN l.Module_Category = 'CALP' THEN l.Skill_Mastery_Level END), 50) as Avg_CALP_Mastery,
        (SELECT COUNT(*) FROM pulse_surveys s WHERE s.Employee_ID = c.Employee_ID) as Total_Surveys_Taken
    FROM employee_core c
    LEFT JOIN learning_cohorts l ON c.Employee_ID = l.Employee_ID
    GROUP BY 
        c.Employee_ID, c.Name, c.Job_Role, c.Hire_Date, c.Final_Salary, 
        c.Avg_Physical_Wellness_Score, c.Avg_Hours_Worked_Per_Month, 
        c.Avg_KPI_Score, c.Attrition_Status;
    """
    
    cursor.execute("DROP VIEW IF EXISTS vw_employee_master;")
    cursor.execute(view_query)
    conn.commit()
    
    # Create Cohort retention specific view
    retention_view = """
    CREATE VIEW vw_cohort_retention AS
    SELECT 
        Job_Role,
        COUNT(Employee_ID) as Total_Employees,
        SUM(CASE WHEN Attrition_Status = 'Left' THEN 1 ELSE 0 END) as Total_Attrited,
        ROUND(CAST(SUM(CASE WHEN Attrition_Status = 'Left' THEN 1 ELSE 0 END) AS FLOAT) / COUNT(Employee_ID) * 100, 2) as Attrition_Rate_Pct,
        AVG(Avg_Hours_Worked_Per_Month) as Avg_Cohort_Hours,
        AVG(Avg_Physical_Wellness_Score) as Avg_Cohort_Wellness,
        AVG(Avg_KPI_Score) as Avg_Cohort_KPI
    FROM vw_employee_master
    GROUP BY Job_Role;
    """
    cursor.execute("DROP VIEW IF EXISTS vw_cohort_retention;")
    cursor.execute(retention_view)
    conn.commit()

    print("Data Pipeline Execution Complete! analytics_engine.db is ready.")
    conn.close()

if __name__ == "__main__":
    build_data_pipeline()
