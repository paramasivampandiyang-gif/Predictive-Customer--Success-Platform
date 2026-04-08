import pandas as pd
import numpy as np
import os
import random

def generate_synthetic_data(num_records=100):
    np.random.seed(42)
    random.seed(42)

    customer_ids = [f"CUST-{100 + i}" for i in range(num_records)]
    names = [f"Customer_{i}" for i in range(num_records)]
    
    # Simulate realistic customer metrics
    login_days = np.random.randint(1, 30, num_records)
    session_duration = np.random.uniform(5.0, 120.0, num_records)
    support_tickets = np.random.poisson(1.5, num_records)
    feature_adoption = np.random.uniform(10.0, 100.0, num_records)
    days_since_last_login = np.random.randint(0, 30, num_records)
    
    # Formulate a logical churn_status
    # Churn is more likely if: low login days, short session, high support tickets, low adoption, high days since last login
    churn_probability = (
        (30 - login_days) * 0.05 +
        (120 - session_duration) * 0.02 +
        support_tickets * 0.15 +
        (100 - feature_adoption) * 0.03 +
        days_since_last_login * 0.1
    )
    
    # Normalize probabilities roughly to 0..1 scale and create labels
    churn_probability = churn_probability / churn_probability.max()
    churn_status = (churn_probability > 0.6).astype(int)

    df = pd.DataFrame({
        "customer_id": customer_ids,
        "name": names,
        "login_days_last_30": login_days,
        "avg_session_duration_mins": session_duration.round(1),
        "support_tickets_opened": support_tickets,
        "feature_adoption_score": feature_adoption.round(1),
        "days_since_last_login": days_since_last_login,
        "churn_status": churn_status
    })

    os.makedirs("../data", exist_ok=True)
    file_path = "../data/customers.csv"
    df.to_csv(file_path, index=False)
    print(f"Generated {num_records} synthetic records successfully at {file_path}.")

if __name__ == "__main__":
    generate_synthetic_data(100)
