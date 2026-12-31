-- SQLite | facts are fictional | 2024-2026 employer-month
-- 1. Annual reference: Nov of year-2 through Oct of year-1, exact integer floor.
CREATE VIEW annual_rebuilt AS
SELECT a.employer,a.year,COUNT(h.month) AS months,SUM(h.headcount) AS sum_headcount,
       AVG(h.headcount) AS annual_avg,
       CASE WHEN SUM(h.headcount)>=1200 THEN 1 ELSE 0 END AS obligated,
       CASE WHEN SUM(h.headcount)>=1200 THEN CAST(SUM(h.headcount)/1200 AS INTEGER) ELSE 0 END AS quota,
       CASE WHEN SUM(h.headcount)>=1200 THEN CAST(SUM(h.headcount)/600 AS INTEGER) ELSE 0 END AS scenario_quota
FROM fact_annual_quota a JOIN fact_headcount h
  ON h.employer=a.employer AND h.month BETWEEN printf('%04d-11',a.year-2) AND printf('%04d-10',a.year-1)
GROUP BY a.employer,a.year;

-- 2. Reconcile events at each cutoff. No post-cutoff completion is exposed as observed.
CREATE VIEW requests_rebuilt AS
SELECT m.employer,m.month,
 SUM(CASE WHEN substr(q.opened,1,7)=m.month THEN 1 ELSE 0 END) opened,
 SUM(CASE WHEN substr(q.closed,1,7)=m.month THEN 1 ELSE 0 END) closed,
 SUM(CASE WHEN substr(q.closed,1,7)=m.month AND q.closed>q.due THEN 1 ELSE 0 END) late,
 SUM(CASE WHEN q.opened<=date(m.month||'-01','+1 month','-1 day') AND
     (q.closed IS NULL OR q.closed>date(m.month||'-01','+1 month','-1 day')) THEN 1 ELSE 0 END) backlog,
 SUM(CASE WHEN q.opened<=date(m.month||'-01','+1 month','-1 day') AND
     (q.closed IS NULL OR q.closed>date(m.month||'-01','+1 month','-1 day')) AND
     q.due<date(m.month||'-01','+1 month','-1 day') THEN 1 ELSE 0 END) overdue,
 SUM(CASE WHEN substr(q.closed,1,7)=m.month THEN julianday(q.closed)-julianday(q.opened) ELSE 0 END) turnaround_days_sum
FROM fact_inclusion_month m LEFT JOIN fact_adjustment_request q ON q.employer=m.employer
GROUP BY m.employer,m.month;

-- 3. Calculate the quota gap per employer before aggregating.
CREATE VIEW monthly_rebuilt AS
SELECT m.month,m.employer,m.headcount,a.obligated,a.quota,a.scenario_quota,m.direct_eligible,
 CASE WHEN a.obligated=1 THEN MAX(a.quota-m.direct_eligible,0) ELSE 0 END gap,
 CASE WHEN a.obligated=1 THEN MAX(a.scenario_quota-m.direct_eligible,0) ELSE 0 END scenario_gap,
 q.opened,q.closed,q.late,q.backlog,q.overdue,q.turnaround_days_sum,
 m.audit_checks,m.audit_pass,m.training_seats,m.training_done
FROM fact_inclusion_month m
JOIN annual_rebuilt a ON a.employer=m.employer AND a.year=CAST(substr(m.month,1,4) AS INTEGER)
JOIN requests_rebuilt q ON q.employer=m.employer AND q.month=m.month;

-- 4. Executive control totals; ratios weighted by their correct denominator.
CREATE VIEW executive_by_month AS
SELECT month,COUNT(*) employers,SUM(headcount) headcount,SUM(obligated) obligated,
 SUM(quota) quota,SUM(CASE WHEN obligated=1 THEN direct_eligible ELSE 0 END) direct_eligible,
 SUM(gap) gap,SUM(scenario_gap) scenario_gap,
 SUM(CASE WHEN obligated=1 AND gap=0 THEN 1 ELSE 0 END) covered_employers,
 SUM(closed) closed,SUM(late) late,SUM(backlog) backlog,SUM(overdue) overdue,
 1.0*(SUM(closed)-SUM(late))/NULLIF(SUM(closed),0) sla,
 SUM(turnaround_days_sum)/NULLIF(SUM(closed),0) mean_days,
 1.0*SUM(audit_pass)/NULLIF(SUM(audit_checks),0) audit_rate,
 1.0*SUM(training_done)/NULLIF(SUM(training_seats),0) training_rate
FROM monthly_rebuilt GROUP BY month;

CREATE VIEW dmaic_year AS
SELECT substr(month,1,4) year,SUM(closed) closed,SUM(late) late,
 1.0*(SUM(closed)-SUM(late))/NULLIF(SUM(closed),0) sla,
 SUM(turnaround_days_sum)/NULLIF(SUM(closed),0) mean_days,
 1.0*SUM(audit_pass)/NULLIF(SUM(audit_checks),0) audit_rate,
 1.0*SUM(training_done)/NULLIF(SUM(training_seats),0) training_rate
FROM monthly_rebuilt GROUP BY substr(month,1,4);
