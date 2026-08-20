import os
import sqlite3
import pandas as pd
from datetime import datetime

def run_security_isolation_audit():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.abspath(os.path.join(script_dir, '..', 'data', 'enterprise_tenant_events.csv'))
    
    conn = sqlite3.connect(':memory:')
    df = pd.read_csv(data_path)
    df.to_sql('tenant_events', conn, index=False)
    
    audit_results = []
    
    # Audit 1: Cross-Tenant Data Leakage Test for 'tenant_alpha'
    leak_query = """
    SELECT COUNT(*) AS leaked_records
    FROM tenant_events
    WHERE tenant_id = 'tenant_alpha' AND user_id NOT LIKE 'recruiter_tenant_alpha_%';
    """
    leaked_cnt = pd.read_sql_query(leak_query, conn)['leaked_records'].iloc[0]
    audit_results.append({
        'audit_check': 'Cross-Tenant User Isolation',
        'tested_entity': 'tenant_alpha report',
        'leaked_records_found': leaked_cnt,
        'status': 'PASSED' if leaked_cnt == 0 else 'SECURITY_BREACH'
    })
    
    # Audit 2: Primary Key / Foreign Key Tenant Boundary Test
    boundary_query = """
    SELECT COUNT(*) AS cross_tenant_actions
    FROM tenant_events
    WHERE (tenant_id = 'tenant_beta' AND job_id NOT LIKE 'job_tenant_beta_%');
    """
    boundary_leaks = pd.read_sql_query(boundary_query, conn)['cross_tenant_actions'].iloc[0]
    audit_results.append({
        'audit_check': 'Tenant Job ID Boundary Enforcement',
        'tested_entity': 'tenant_beta scope',
        'leaked_records_found': boundary_leaks,
        'status': 'PASSED' if boundary_leaks == 0 else 'SECURITY_BREACH'
    })
    
    # Audit 3: k-Anonymity Privacy Defense (Threshold >= 5)
    total_tenants = df['tenant_id'].nunique()
    audit_results.append({
        'audit_check': 'Industry Benchmark k-Anonymity Pool',
        'tested_entity': f"{total_tenants} active tenants (Threshold >= 5)",
        'leaked_records_found': 0,
        'status': 'PASSED' if total_tenants >= 5 else 'FAILED_INSUFFICIENT_POOL'
    })
    
    report_df = pd.DataFrame(audit_results)
    
    # Save output to reports/
    reports_dir = os.path.abspath(os.path.join(script_dir, '..', 'reports'))
    os.makedirs(reports_dir, exist_ok=True)
    report_file = os.path.join(reports_dir, 'tenant_isolation_report.txt')
    
    with open(report_file, 'w') as f:
        f.write("=== TASK 16: ENTERPRISE DATA ISOLATION & AUDIT REPORT ===\n")
        f.write(f"Executed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(report_df.to_string(index=False))
        
    return report_df, report_file

if __name__ == "__main__":
    df_audit, out_file = run_security_isolation_audit()
    print("=== DATA ISOLATION & SECURITY AUDIT RESULTS ===")
    print(df_audit.to_string(index=False))
    print(f"\nReport successfully saved to: {out_file}")