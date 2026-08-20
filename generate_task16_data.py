import os
import pandas as pd
import numpy as np
import uuid
from datetime import datetime, timedelta

# Reproducible seed
np.random.seed(1616)

start_time = datetime(2026, 7, 1, 9, 0, 0)
tenants = [
    ('tenant_alpha', 'Tech Enterprises Inc.', 0.30),
    ('tenant_beta', 'Global FinCorp', 0.25),
    ('tenant_gamma', 'Apex Logistics', 0.18),
    ('tenant_delta', 'HealthCare Systems', 0.12),
    ('tenant_epsilon', 'EduSmart Labs', 0.09),
    ('tenant_zeta', 'RetailHub Direct', 0.06)
]

tenant_ids = [t[0] for t in tenants]
tenant_weights = [t[2] for t in tenants]

rows = []
total_actions = 1800

for _ in range(total_actions):
    action_id = f"act_{uuid.uuid4().hex[:8]}"
    tenant_id = np.random.choice(tenant_ids, p=tenant_weights)
    user_id = f"recruiter_{tenant_id}_{np.random.randint(1, 6)}"
    job_id = f"job_{tenant_id}_{np.random.randint(101, 120)}"
    candidate_id = f"cand_{uuid.uuid4().hex[:6]}"
    
    timestamp = start_time + timedelta(days=int(np.random.randint(0, 45)), minutes=int(np.random.randint(0, 1440)))
    
    # Event funnel: view -> shortlist -> interview -> hire
    action_type = np.random.choice(
        ['candidate_viewed', 'candidate_shortlisted', 'interview_scheduled', 'candidate_hired'],
        p=[0.50, 0.28, 0.15, 0.07]
    )
    
    # Time to complete stage (days)
    time_to_stage_days = int(np.random.normal(12, 3)) if action_type == 'candidate_hired' else None
    
    rows.append([
        action_id, tenant_id, user_id, job_id, candidate_id,
        action_type, timestamp, time_to_stage_days
    ])

df = pd.DataFrame(rows, columns=[
    'action_id', 'tenant_id', 'user_id', 'job_id', 'candidate_id',
    'action_type', 'timestamp', 'time_to_hire_days'
])

output_dir = os.path.dirname(os.path.abspath(__file__))
output_file = os.path.join(output_dir, 'enterprise_tenant_events.csv')
df.to_csv(output_file, index=False)

print(f"Task 16 dataset generated successfully: {len(df)} actions across {len(tenant_ids)} tenants.")