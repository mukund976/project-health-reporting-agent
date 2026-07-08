# Project Health Reporting Agent
# Zycus Professional Services
# Excel data loader
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class ProjectDataLoader:
    def __init__(self):
        self.missing_fields = []
        self.data_quality_notes = []
    
    def load_project_plan(self, filepath: str) -> Dict[str, Any]:
        """Load Excel project plan with graceful degradation"""
        self.missing_fields = []
        self.data_quality_notes = []
        
        try:
            xls = pd.ExcelFile(filepath)
            sheets = {s.lower(): s for s in xls.sheet_names}
        except Exception as e:
            raise ValueError(f"Cannot open project plan: {e}")
        
        data = {}
        data['summary'] = self._load_sheet_safe(xls, sheets, ['summary', 'overview', 'project'], self._default_summary())
        data['milestones'] = self._load_sheet_safe(xls, sheets, ['milestone', 'milestones'], pd.DataFrame())
        data['tasks'] = self._load_sheet_safe(xls, sheets, ['task', 'tasks', 'schedule', 'plan'], pd.DataFrame())
        data['budget'] = self._load_sheet_safe(xls, sheets, ['budget', 'finance', 'cost'], pd.DataFrame())
        data['risks'] = self._load_sheet_safe(xls, sheets, ['risk', 'risks', 'issue', 'issues', 'blocker', 'blockers'], pd.DataFrame())
        data['stakeholder'] = self._load_sheet_safe(xls, sheets, ['stakeholder', 'sentiment', 'csat'], pd.DataFrame())
        
        # Parse into structured metrics
        metrics = self._extract_metrics(data, filepath)
        metrics['data_quality'] = {
            'missing_fields': self.missing_fields,
            'notes': self.data_quality_notes,
            'sheets_found': list(sheets.keys())
        }
        return metrics
    
    def _load_sheet_safe(self, xls, sheets_map, keys, default):
        for k in keys:
            for sheet_lower, sheet_actual in sheets_map.items():
                if k in sheet_lower:
                    try:
                        df = pd.read_excel(xls, sheet_actual)
                        df.columns = [str(c).strip().lower().replace(' ', '_') for c in df.columns]
                        return df
                    except Exception:
                        continue
        self.missing_fields.append(f"sheet:{'/'.join(keys)}")
        return default
    
    def _default_summary(self):
        return pd.DataFrame([{
            'project_name': 'Unknown',
            'project_manager': 'TBD',
            'start_date': datetime.now() - timedelta(days=45),
            'end_date': datetime.now() + timedelta(days=45),
            'client': 'Zycus Client'
        }])
    
    def _extract_metrics(self, data, filepath):
        import os
        summary = data['summary']
        # Helper safe get
        def sget(df, keys, default=None):
            if isinstance(df, pd.DataFrame) and not df.empty:
                for k in keys:
                    if k in df.columns:
                        v = df[k].iloc[0]
                        if pd.notna(v):
                            return v
                # try first cell
                try:
                    return df.iloc[0,0]
                except: pass
            return default
        
        project_name = sget(summary, ['project_name','project','name'], os.path.basename(filepath).replace('.xlsx','').replace('_',' '))
        pm = sget(summary, ['project_manager','pm','owner'], 'Unassigned')
        client = sget(summary, ['client','customer'], 'Enterprise Client')
        
        # Milestones
        ms = data['milestones']
        total_milestones = len(ms) if not ms.empty else 0
        if total_milestones > 0:
            # try detect status columns
            status_col = next((c for c in ms.columns if 'status' in c), None)
            date_col = next((c for c in ms.columns if 'date' in c and 'actual' not in c and 'plan' in c or 'due' in c or 'target' in c), ms.columns[1] if len(ms.columns)>1 else None)
            actual_col = next((c for c in ms.columns if 'actual' in c), None)
            critical_col = next((c for c in ms.columns if 'critical' in c or 'priority' in c), None)
            on_time = 0
            missed_critical = False
            for _, row in ms.iterrows():
                status = str(row.get(status_col, '')).lower() if status_col else ''
                is_complete = 'complet' in status or 'done' in status or 'green' in status
                # Simplified
                if is_complete or 'on' in status or 'track' in status:
                    on_time += 1
                if critical_col and str(row.get(critical_col,'')).lower() in ['critical','p0','high','yes','true','y']:
                    if 'miss' in status or 'delay' in status or 'red' in status:
                        missed_critical = True
            milestone_on_time_pct = (on_time/total_milestones*100) if total_milestones else 75
        else:
            self.missing_fields.append('milestones_detail')
            total_milestones = 5
            on_time = 3
            milestone_on_time_pct = 60
            missed_critical = False
        
        # Tasks / Schedule
        tasks = data['tasks']
        if not tasks.empty:
            # Look for planned/actual dates or % complete
            pct_col = next((c for c in tasks.columns if 'complete' in c or '%' in c or 'progress' in c), None)
            if pct_col:
                try:
                    avg_complete = tasks[pct_col].astype(str).str.replace('%','').astype(float).mean()
                except: avg_complete = 55
            else:
                avg_complete = 55
            # slippage estimate
            planned_col = next((c for c in tasks.columns if 'planned' in c and 'date' in c or c=='plan_end' or 'due'==c), None)
            actual_col = next((c for c in tasks.columns if 'actual' in c), None)
            schedule_slippage = max(0, 70 - avg_complete) * 0.3  # heuristic
            schedule_slippage = round(min(schedule_slippage, 30), 1)
        else:
            self.missing_fields.append('tasks_detail')
            avg_complete = 55
            schedule_slippage = 10.0
        
        # Budget
        budget_df = data['budget']
        if not budget_df.empty:
            # Try find EV, AC, PV or budget/actual
            def find_val(names):
                for n in names:
                    col = next((c for c in budget_df.columns if n in c), None)
                    if col:
                        try:
                            return float(budget_df[col].sum())
                        except: pass
                return None
            planned = find_val(['planned','budget','pv','baseline']) or 1000000
            actual = find_val(['actual','ac','spent','cost']) or planned*0.6
            earned = find_val(['earned','ev']) or actual*0.95
            cpi = earned/actual if actual>0 else 0.92
            budget_variance_pct = ((actual-earned)/earned*100) if earned>0 else 8.0
            budget_total = planned
            budget_spent = actual
        else:
            self.missing_fields.append('budget_detail')
            cpi = 0.92
            budget_variance_pct = 8.0
            budget_total = 1200000
            budget_spent = 650000
        
        # Risks / Blockers
        risks = data['risks']
        critical_blockers = 0
        high_risks = 0
        oldest_blocker_days = 0
        escalation_flag = False
        if not risks.empty:
            # detect severity
            sev_col = next((c for c in risks.columns if 'sever' in c or 'prior' in c or 'critical' in c or 'impact' in c), None)
            status_col = next((c for c in risks.columns if 'status' in c), None)
            age_col = next((c for c in risks.columns if 'age' in c or 'days' in c or 'open' in c), None)
            for _, r in risks.iterrows():
                sev = str(r.get(sev_col, '')).lower() if sev_col else 'medium'
                stat = str(r.get(status_col, 'open')).lower() if status_col else 'open'
                if 'clos' in stat: continue
                if sev in ['p0','critical','high','blocker','red','1']:
                    if 'block' in ' '.join([str(x).lower() for x in r.values]) or sev in ['p0','critical']:
                        critical_blockers +=1
                    high_risks +=1
                age = r.get(age_col, 0) if age_col else 5
                try: age = int(age)
                except: age = 5
                oldest_blocker_days = max(oldest_blocker_days, age)
                # escalation detection
                if 'escalat' in ' '.join([str(x).lower() for x in r.values]):
                    escalation_flag = True
        else:
            self.missing_fields.append('risks_detail')
            high_risks = 2
            critical_blockers = 0
        
        # Stakeholder
        st = data['stakeholder']
        if not st.empty:
            sent_col = next((c for c in st.columns if 'sentiment' in c or 'csat' in c or 'score' in c or 'nps' in c or 'rating' in c), st.columns[-1])
            try:
                vals = pd.to_numeric(st[sent_col], errors='coerce').dropna()
                stakeholder_score = float(vals.mean()) if not vals.empty else 3.5
                # normalize if 0-10 or 0-100
                if stakeholder_score > 5.5:
                    if stakeholder_score <= 10:
                        stakeholder_score = stakeholder_score/2
                    else:
                        stakeholder_score = stakeholder_score/20
                stakeholder_score = max(1, min(5, stakeholder_score))
            except:
                stakeholder_score = 3.5
        else:
            self.missing_fields.append('stakeholder_sentiment')
            stakeholder_score = 3.5
        
        metrics = {
            'project_name': project_name,
            'project_manager': pm,
            'client': client,
            'report_date': datetime.now().strftime('%Y-%m-%d'),
            'schedule_slippage_pct': round(schedule_slippage,1),
            'percent_complete': round(avg_complete,1),
            'milestone_total': total_milestones,
            'milestone_on_time_pct': round(milestone_on_time_pct,1),
            'milestone_missed_critical': missed_critical,
            'cpi': round(cpi,2),
            'budget_variance_pct': round(budget_variance_pct,1),
            'budget_total': budget_total,
            'budget_spent': budget_spent,
            'critical_blockers': critical_blockers,
            'high_risks_open': max(high_risks, critical_blockers),
            'oldest_blocker_days': oldest_blocker_days,
            'stakeholder_sentiment': round(stakeholder_score,1),
            'escalation_flag': escalation_flag,
            'source_file': os.path.basename(filepath)
        }
        return metrics

if __name__ == '__main__':
    import sys, json
    loader = ProjectDataLoader()
    m = loader.load_project_plan(sys.argv[1] if len(sys.argv)>1 else 'sample.xlsx')
    print(json.dumps(m, indent=2))
