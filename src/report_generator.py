# report_generator.py
# Zycus Professional Services
# Weekly markdown + JSON output

import json, os
from datetime import datetime

def render_markdown(project_metrics, rag_result):
    m = project_metrics
    r = rag_result
    md = f"""# Project Health Weekly – {m['project_name']}
**Date:** {m['report_date']} | **PM:** {m['project_manager']} | **Client:** {m['client']}

## RAG Status: {r['rag_status'].upper()} — {r['health_score']}/100
**Confidence:** {r['confidence_pct']}%

> {r['executive_brief']}

### Pillar Scores
| Pillar | Score |
|---|---|
"""
    for k,v in r['pillar_scores'].items():
        md += f"| {k.replace('_',' ').title()} | {v}/100 |\n"
    md += f"""
### Key Metrics
- Schedule Slippage: {m['schedule_slippage_pct']}%
- Percent Complete: {m['percent_complete']}%
- CPI: {m['cpi']} | Budget Variance: {m['budget_variance_pct']}%
- Milestones On-Time: {m['milestone_on_time_pct']}% ({m['milestone_total']} total)
- Critical Blockers: {m['critical_blockers']} (oldest {m['oldest_blocker_days']}d)
- High Risks Open: {m['high_risks_open']}
- Stakeholder Sentiment: {m['stakeholder_sentiment']}/5

### Top Drivers
"""
    for d in r['top_drivers']:
        md += f"- {d}\n"
    md += "\n### Recommendations\n"
    for rec in r['reasoning']['recommendations']:
        md += f"- {rec}\n"
    if r['overrides']:
        md += "\n### Overrides / Alerts\n"
        for o in r['overrides']:
            md += f"- {o}\n"
    dq = m.get('data_quality',{})
    if dq.get('missing_fields'):
        md += "\n### Data Quality\n"
        md += f"Missing: {', '.join(dq['missing_fields'])}\n"
    md += f"\n---\n*Zycus Professional Services – Project Health Reporting – Confidential – {datetime.now().strftime('%d %b %Y')}*\n"
    return md

def save_outputs(project_metrics, rag_result, out_dir='outputs/weekly'):
    os.makedirs(out_dir, exist_ok=True)
    name = project_metrics['project_name'].replace(' ','_').replace('/','_')
    # clean problematic chars
    import re
    name = re.sub(r'[^\w\-_.()]', '_', name)
    date = project_metrics['report_date']
    base = f"{out_dir}/{name}_{date}"
    out = {**project_metrics, **rag_result}
    with open(base+'.json','w', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    md = render_markdown(project_metrics, rag_result)
    with open(base+'.md','w', encoding='utf-8') as f:
        f.write(md)
    return base+'.json', base+'.md'
