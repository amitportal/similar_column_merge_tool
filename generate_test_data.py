import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_contextual_test_data():
    """
    Generate synthetic CSV files based on the provided column headers
    """
    # Sample data for different column types
    project_ids = [f"P{str(i).zfill(4)}" for i in range(1001, 1051)]
    engagement_names = [f"Engagement_{i}" for i in range(1, 51)]
    contract_numbers = [f"CN-{str(i).zfill(4)}" for i in range(1001, 1051)]
    agreement_ids = [f"AG-{str(i).zfill(4)}" for i in range(1001, 1051)]
    org_codes = [f"ORG{i:03d}" for i in range(101, 151)]
    cost_centers = [f"CC{i:03d}" for i in range(101, 151)]
    
    departments = ["Engineering", "Consulting", "Cybersecurity", "AI/ML", "government", "Commercial"]
    divisions = ["government", "Commercial", "State & Local", "International"]
    practice_areas = ["Digital Transformation", "AI Strategy", "Cybersecurity", "Cloud", "Data Analytics", "Process Optimization"]
    service_lines = ["Advisory", "Implementation", "Managed Services", "Training"]
    offering_types = ["Staff Augmentation", "Project-Based", "Retainer", "Outcome-Based"]
    program_names = ["Modernization", "Migration", "Optimization", "Transformation"]
    initiative_titles = ["Digital Modernization", "Cloud Migration", "AI Implementation", "Process Automation"]
    
    # People names
    project_managers = [f"PM_{name}_{i}" for i, name in enumerate(random.choices(["Johnson", "Smith", "Williams", "Brown", "Jones"], k=50), 1)]
    engagement_leads = [f"EL_{name}_{i}" for i, name in enumerate(random.choices(["Davis", "Miller", "Wilson", "Moore", "Taylor"], k=50), 1)]
    client_contacts = [f"CC_{name}_{i}" for i, name in enumerate(random.choices(["Anderson", "Thomas", "Jackson", "White", "Harris"], k=50), 1)]
    
    # Industries and clients
    client_industries = ["Defense", "Healthcare", "Financial Services", "Technology", "Government", "Education"]
    industry_sectors = ["government Government", "State Government", "Commercial", "Non-Profit"]
    
    # Government specific
    government_agencies = ["DoD", "HHS", "DHS", "Treasury", "Justice", "State"]
    government_offices = ["FEMA", "IRS", "FBI", "CIA", "NSA", "GSA"]
    state_agencies = ["DMV", "DOT", "HHS", "Education", "Revenue"]
    
    # Commercial clients
    commercial_clients = ["TechCorp", "FinServe", "HealthPlus", "GovSolutions", "DataSystems"]
    
    # Generate first CSV file with some columns from the header list (focusing on government projects)
    n_records = 50
    
    data1 = {
        "Project_ID": project_ids[:n_records],
        "Client_Code": [f"FC{i:03d}" for i in range(1, n_records+1)],  # government Client codes
        "Engagement_Name": [random.choice(engagement_names) for _ in range(n_records)],
        "Engagement_Title": [f"government_{random.choice(practice_areas)}_Project_{i}" for i in range(1, n_records+1)],
        "Contract_Number": [random.choice(contract_numbers) for _ in range(n_records)],
        "Agreement_ID": [random.choice(agreement_ids) for _ in range(n_records)],
        "Org_Code": [random.choice(org_codes) for _ in range(n_records)],
        "Cost_Center": [random.choice(cost_centers) for _ in range(n_records)],
        "Department_Name": [random.choice(departments) for _ in range(n_records)],
        "Division": ["government"] * n_records,  # All government projects
        "Practice_Area": [random.choice(practice_areas) for _ in range(n_records)],
        "Service_Line": [random.choice(service_lines) for _ in range(n_records)],
        "Offering_Type": [random.choice(offering_types) for _ in range(n_records)],
        "Program_Name": [random.choice(program_names) for _ in range(n_records)],
        "Initiative_Title": [random.choice(initiative_titles) for _ in range(n_records)],
        "Project_Manager": [random.choice(project_managers) for _ in range(n_records)],
        "Engagement_Lead": [random.choice(engagement_leads) for _ in range(n_records)],
        "Client_Contact": [random.choice(client_contacts) for _ in range(n_records)],
        "Client_Industry": [random.choice(client_industries) for _ in range(n_records)],
        "Industry_Sector": ["government Government"] * n_records,  # All government
        "Government_Agency": [random.choice(government_agencies) for _ in range(n_records)],
        "government_Office": [random.choice(government_offices) for _ in range(n_records)],
        "Start_Date": [(datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d") for _ in range(n_records)],
        "End_Date": [(datetime(2023, 1, 1) + timedelta(days=random.randint(365, 730))).strftime("%Y-%m-%d") for _ in range(n_records)],
        "Planned_Budget": [round(random.uniform(500000, 5000000), 2) for _ in range(n_records)],  # Higher budgets for government
        "Approved_Budget": [round(random.uniform(480000, 4900000), 2) for _ in range(n_records)],
        "Expense_Total": [round(random.uniform(400000, 4500000), 2) for _ in range(n_records)],
        "Hours_Worked": [random.randint(1000, 10000) for _ in range(n_records)],
        "Resource_Name": [f"Resource_{random.choice(['A', 'B', 'C', 'D', 'E'])}_{i}" for i in range(1, n_records+1)],
        "Resource_Role": random.choices(["Engineer", "Architect", "Analyst", "Specialist", "Manager"], k=n_records),
        "Customer_Satisfaction": [round(random.uniform(4.0, 5.0), 2) for _ in range(n_records)],
        "KPI_Name": [f"KPI_{random.choice(['Delivery', 'Quality', 'Efficiency', 'Satisfaction'])}" for _ in range(n_records)],
        "Metric_Value": [round(random.uniform(85, 98), 2) for _ in range(n_records)],
    }
    
    # Generate second CSV file with similar but differently named columns (focusing on Commercial projects)
    data2 = {
        "Engagement_ID": [f"E{pid[1:]}" for pid in project_ids[:n_records]],  # Related to Project_ID
        "Customer_Code": [f"CC{i:03d}" for i in range(1, n_records+1)],  # Related to Client_Code
        "Project_Name": [f"Engagement_{i}_Commercial" for i in range(1, n_records+1)],  # Related to Engagement_Name
        "Project_Title": [f"Commercial_{random.choice(practice_areas)}_Engagement_{i}" for i in range(1, n_records+1)],  # Related to Engagement_Title
        "Deal_Number": [f"DN-{str(i).zfill(4)}" for i in range(2001, 2051)],  # Related to Contract_Number
        "Contract_ID": [f"CT-{str(i).zfill(4)}" for i in range(2001, 2051)],  # Related to Agreement_ID
        "Business_Unit": [random.choice(org_codes) for _ in range(n_records)],  # Related to Org_Code
        "Account_Code": [random.choice(cost_centers) for _ in range(n_records)],  # Related to Cost_Center
        "Business_Department": [random.choice(departments) for _ in range(n_records)],  # Related to Department_Name
        "Business_Segment": ["Commercial"] * n_records,  # Related to Division
        "Solution_Area": [random.choice(practice_areas) for _ in range(n_records)],  # Related to Practice_Area
        "Delivery_Type": [random.choice(service_lines) for _ in range(n_records)],  # Related to Service_Line
        "Service_Model": [random.choice(offering_types) for _ in range(n_records)],  # Related to Offering_Type
        "Strategic_Initiative": [random.choice(program_names) for _ in range(n_records)],  # Related to Program_Name
        "Project_Description": [random.choice(initiative_titles) for _ in range(n_records)],  # Related to Initiative_Title
        "Project_Director": [random.choice(project_managers) for _ in range(n_records)],  # Related to Project_Manager
        "Account_Lead": [random.choice(engagement_leads) for _ in range(n_records)],  # Related to Engagement_Lead
        "Primary_Contact": [random.choice(client_contacts) for _ in range(n_records)],  # Related to Client_Contact
        "Market_Segment": [random.choice(client_industries) for _ in range(n_records)],  # Related to Client_Industry
        "Sector_Type": ["Commercial"] * n_records,  # Related to Industry_Sector
        "Client_Type": [random.choice(commercial_clients) for _ in range(n_records)],  # Different from Government_Agency
        "Division_Office": [random.choice(["Sales", "Operations", "Strategy"]) for _ in range(n_records)],  # Related to government_Office
        "Project_Start": [(datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d") for _ in range(n_records)],  # Related to Start_Date
        "Project_End": [(datetime(2023, 1, 1) + timedelta(days=random.randint(365, 730))).strftime("%Y-%m-%d") for _ in range(n_records)],  # Related to End_Date
        "Budget_Allocated": [round(random.uniform(100000, 2000000), 2) for _ in range(n_records)],  # Different budget range for commercial
        "Authorized_Budget": [round(random.uniform(95000, 1900000), 2) for _ in range(n_records)],
        "Actual_Spend": [round(random.uniform(80000, 1800000), 2) for _ in range(n_records)],  # Related to Expense_Total
        "Labor_Hours": [random.randint(500, 5000) for _ in range(n_records)],  # Related to Hours_Worked
        "Team_Member": [f"TM_{random.choice(['X', 'Y', 'Z', 'W'])}_{i}" for i in range(1, n_records+1)],  # Related to Resource_Name
        "Role_Title": random.choices(["Consultant", "Specialist", "Associate", "Director", "Coordinator"], k=n_records),  # Related to Resource_Role
        "Client_Satisfaction": [round(random.uniform(4.2, 5.0), 2) for _ in range(n_records)],  # Related to Customer_Satisfaction
        "Performance_Metric": [f"PM_{random.choice(['Revenue', 'Growth', 'Satisfaction', 'Efficiency'])}" for _ in range(n_records)],  # Related to KPI_Name
        "Score_Value": [round(random.uniform(80, 97), 2) for _ in range(n_records)],  # Related to Metric_Value
    }
    
    # Create DataFrames
    df1 = pd.DataFrame(data1)
    df2 = pd.DataFrame(data2)
    
    # Save to CSV files
    df1.to_csv("government_projects.csv", index=False)
    df2.to_csv("commercial_engagements.csv", index=False)
    
    print(f"Created government_projects.csv with {len(df1)} rows and {len(df1.columns)} columns")
    print(f"Created commercial_engagements.csv with {len(df2)} rows and {len(df2.columns)} columns")
    print("\ngovernment Projects columns:", list(df1.columns))
    print("Commercial Engagements columns:", list(df2.columns))
    
    # Show a few sample rows to verify
    print("\nSample from government projects:")
    print(df1.head(2))
    
    print("\nSample from commercial engagements:")
    print(df2.head(2))
    
    return df1, df2

def generate_simple_test_files():
    """
    Generate simpler test files that clearly demonstrate column matching
    """
    # Simple test file 1 - government contracts
    data1 = {
        "Project_ID": ["P001", "P002", "P003"],
        "Cost_Center": ["CC101", "CC102", "CC103"],
        "Expense_Total": [1500000, 2500000, 3000000],
        "Start_Date": ["2023-01-15", "2023-02-20", "2023-03-10"],
        "Project_Manager": ["PM_Smith_1", "PM_Johnson_2", "PM_Williams_3"],
        "Client_Industry": ["Defense", "Healthcare", "Financial Services"]
    }
    
    # Simple test file 2 - Commercial contracts with semantically similar but differently named columns
    data2 = {
        "Engagement_ID": ["E001", "E002", "E003"],
        "Org_Code": ["CC101", "CC102", "CC103"],  # Should match Cost_Center
        "Actual_Spend": [1480000, 2520000, 2950000],    # Should match Expense_Total
        "Launch_Date": ["2023-01-20", "2023-02-25", "2023-03-15"],  # Should match Start_Date
        "Account_Manager": ["AM_Smith_1", "AM_Johnson_2", "AM_Williams_3"],  # Should match Project_Manager
        "Market_Segment": ["Defense", "Healthcare", "Financial Services"]  # Should match Client_Industry
    }
    
    df1 = pd.DataFrame(data1)
    df2 = pd.DataFrame(data2)
    
    df1.to_csv("government_test.csv", index=False)
    df2.to_csv("commercial_test.csv", index=False)
    
    print(f"\nCreated government_test.csv with {len(df1)} rows and {len(df1.columns)} columns")
    print(f"Created commercial_test.csv with {len(df2)} rows and {len(df2.columns)} columns")
    print("\ngovernment Test File columns:", list(df1.columns))
    print("Commercial Test File columns:", list(df2.columns))

if __name__ == "__main__":
    generate_contextual_test_data()
    generate_simple_test_files()
    print("\nContextual test CSV files generated successfully!")