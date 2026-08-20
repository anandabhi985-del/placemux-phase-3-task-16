import os
import sqlite3
import pandas as pd
import numpy as np

def get_db_connection():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.abspath(os.path.join(script_dir, '..', 'data', 'enterprise_tenant_events.csv'))
    
    conn = sqlite3.connect(':memory:')
    df = pd.read_csv(data_path)
    df.to_sql('tenant_events', conn, index=False)
    return conn

def get_tenant_dashboard(tenant_id: str):
    """
    Enforces Strict Row-Level Tenant Isolation.
    Only returns metrics for the requested tenant_id.
    """
    conn = get_db_connection()
    query = """
    SELECT 
        tenant_id,
        COUNT(DISTINCT job_id) AS active_jobs,
        COUNT(DISTINCT user_id) AS active_recruiters,
        COUNT(DISTINCT CASE WHEN action_type = 'candidate_shortlisted' THEN candidate_id END) AS shortlisted_candidates,
        COUNT(DISTINCT CASE WHEN action_type = 'candidate_hired' THEN candidate_id END) AS hired_candidates,
        ROUND(100.0 * COUNT(DISTINCT CASE WHEN action_type = 'candidate_hired' THEN candidate_id END) / 
              NULLIF(COUNT(DISTINCT CASE WHEN action_type = 'candidate_shortlisted' THEN candidate_id END), 0), 2) AS shortlist_to_hire_pct,
        ROUND(AVG(time_to_hire_days), 1) AS avg_time_to_hire_days
    FROM tenant_events
    WHERE tenant_id = ?
    GROUP BY tenant_id;
    """
    tenant_df = pd.read_sql_query(query, conn, params=(tenant_id,))
    return tenant_df

def get_privacy_safe_industry_benchmark(min_tenant_k_anonymity: int = 5):
    """
    Computes aggregated industry benchmark with k-anonymity protection (k >= 5).
    Fails or suppresses output if fewer than k tenants are present to prevent reverse-engineering.
    """
    conn = get_db_connection()
    
    # 1. Verification of tenant count threshold
    k_check_query = "SELECT COUNT(DISTINCT tenant_id) AS total_tenants FROM tenant_events;"
    total_tenants = pd.read_sql_query(k_check_query, conn)['total_tenants'].iloc[0]
    
    if total_tenants < min_tenant_k_anonymity:
        raise ValueError(f"Privacy Violation: Only {total_tenants} tenants found. Minimum required is {min_tenant_k_anonymity}.")
        
    # 2. Aggregated industry benchmarks (Rounded to prevent exact value reconstruction)
    benchmark_query = """
    WITH per_tenant_rates AS (
        SELECT 
            tenant_id,
            100.0 * COUNT(DISTINCT CASE WHEN action_type = 'candidate_hired' THEN candidate_id END) / 
            NULLIF(COUNT(DISTINCT CASE WHEN action_type = 'candidate_shortlisted' THEN candidate_id END), 0) AS hire_rate,
            AVG(time_to_hire_days) AS avg_time
        FROM tenant_events
        GROUP BY tenant_id
    )
    SELECT 
        'Industry Benchmark (Aggregated)' AS benchmark_scope,
        COUNT(tenant_id) AS anonymized_tenant_pool_size,
        ROUND(AVG(hire_rate), 1) AS benchmark_avg_hire_rate_pct,
        ROUND(AVG(avg_time), 1) AS benchmark_avg_time_to_hire_days
    FROM per_tenant_rates;
    """
    benchmark_df = pd.read_sql_query(benchmark_query, conn)
    return benchmark_df

if __name__ == "__main__":
    t_df = get_tenant_dashboard('tenant_alpha')
    b_df = get_privacy_safe_industry_benchmark()
    
    print("=== TENANT ISOLATED REPORT (ALPHA) ===")
    print(t_df.to_string(index=False))
    print("\n=== PRIVACY-PRESERVED INDUSTRY BENCHMARK ===")
    print(b_df.to_string(index=False))