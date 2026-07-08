# rag_engine.py
# Zycus Professional Services - Project Health Reporting Agent

import yaml

class RAGEngine:
    def __init__(self, config_path='config/rag_weights.yaml'):
        try:
            with open(config_path, 'r') as f:
                self.cfg = yaml.safe_load(f)
        except:
            self.cfg = {
                'scoring': {
                    'schedule_slippage':0.25,
                    'budget_burn':0.20,
                    'milestone_health':0.20,
                    'blockers':0.15,
                    'stakeholder_sentiment':0.10,
                    'risk_exposure':0.10
                },
                'thresholds': {'green_min':75,'amber_min':50},
                'confidence': {'min_confidence':40}
            }
    
    def score(self, m):
        schedule = self._score_schedule(m.get('schedule_slippage_pct', 10))
        budget = self._score_budget(m.get('cpi',0.92), m.get('budget_variance_pct',8))
        milestone = max(0,min(100,m.get('milestone_on_time_pct',70)))
        blockers = self._score_blockers(m.get('critical_blockers',0), m.get('oldest_blocker_days',0))
        stakeholder = (m.get('stakeholder_sentiment',3.5)/5.0)*100
        risk = self._score_risk(m.get('high_risks_open',2))
        
        scores = {
            'schedule_slippage': schedule,
            'budget_burn': budget,
            'milestone_health': milestone,
            'blockers': blockers,
            'stakeholder_sentiment': stakeholder,
            'risk_exposure': risk
        }
        w = self.cfg['scoring']
        health = sum(scores[k]*w.get(k,0) for k in scores)
        health = round(health,1)
        
        t = self.cfg.get('thresholds', {'green_min':75,'amber_min':50})
        if health >= t['green_min']:
            rag='Green'
        elif health >= t['amber_min']:
            rag='Amber'
        else:
            rag='Red'
        
        overrides = []
        if m.get('oldest_blocker_days',0) >= 14 and m.get('critical_blockers',0) >0:
            rag='Red'; overrides.append(f"Critical blocker aged {m['oldest_blocker_days']}d (>14d)")
        if m.get('milestone_missed_critical'):
            rag='Red'; overrides.append("Critical milestone missed - no recovery")
        if m.get('budget_variance_pct',0) > 25:
            rag='Red'; overrides.append(f"Budget overrun {m['budget_variance_pct']}% >25%")
        if m.get('escalation_flag'):
            rag='Red'; overrides.append("Formal stakeholder escalation logged")
        
        if rag=='Green' and (m.get('critical_blockers',0)>=1 or m.get('stakeholder_sentiment',5) <3.0):
            rag='Amber'; overrides.append('Amber floor: active critical blocker / low sentiment')
        
        dq = m.get('data_quality', {})
        missing = dq.get('missing_fields', [])
        confidence = 100 - len([x for x in missing if 'detail' in x])*15 - len(missing)*5
        confidence = max(40, min(95, confidence))
        if confidence < 60 and rag=='Green':
            rag='Amber'
            overrides.append('Low confidence downgrade')
        
        drivers = sorted(scores.items(), key=lambda x: x[1])
        top_drivers = [f"{k.replace('_',' ').title()} ({v:.0f}/100)" for k,v in drivers[:3]]
        
        reasoning = self._build_reasoning(m, rag, health, scores, top_drivers, confidence, overrides)
        
        return {
            'rag_status': rag,
            'health_score': health,
            'confidence_pct': confidence,
            'pillar_scores': {k: round(v,1) for k,v in scores.items()},
            'top_drivers': top_drivers,
            'overrides': overrides,
            'reasoning': reasoning,
            'executive_brief': reasoning['brief']
        }
    
    def _score_schedule(self, slip):
        if slip <=0: return 100
        if slip <=5: return 100 - slip*4
        if slip <=15: return 80 - (slip-5)*2.5
        return max(10, 55 - (slip-15)*2)
    def _score_budget(self, cpi, var):
        if cpi >=1.0: base=100
        elif cpi >=0.95: base=80 + (cpi-0.95)*400
        elif cpi >=0.85: base=50 + (cpi-0.85)*300
        else: base= max(10, cpi*50)
        if var>15: base-=15
        elif var>5: base-=5
        return max(10,min(100,base))
    def _score_blockers(self, n, age):
        s = 100 - n*25
        if age>7: s-=10
        if age>14: s-=15
        return max(0,s)
    def _score_risk(self, n):
        if n<=1: return 90
        if n<=3: return 65
        if n<=5: return 40
        return 20
    
    def _build_reasoning(self, m, rag, health, scores, drivers, confidence, overrides):
        slip = m.get('schedule_slippage_pct',0)
        cpi = m.get('cpi',0)
        ms = m.get('milestone_on_time_pct',0)
        blk = m.get('critical_blockers',0)
        sent = m.get('stakeholder_sentiment',0)
        parts = []
        if slip >15: parts.append(f"schedule {slip}% behind plan - critical delay")
        elif slip >5: parts.append(f"schedule {slip}% behind - UAT / integration slip")
        else: parts.append(f"schedule on track ({slip}% variance)")
        if blk>0:
            parts.append(f"{blk} critical blocker{'s' if blk>1 else ''} open, oldest {m.get('oldest_blocker_days',0)}d")
        else:
            parts.append("no critical blockers")
        if cpi <0.85: parts.append(f"budget stressed CPI {cpi}")
        elif cpi <0.95: parts.append(f"budget watch CPI {cpi}")
        else: parts.append(f"budget healthy CPI {cpi}")
        parts.append(f"milestones {ms}% on-time")
        parts.append(f"stakeholder {sent}/5")
        
        brief = f"{rag.upper()} – {health}/100, Confidence {confidence}%. " + ". ".join(parts[:3]).capitalize() + "."
        
        recs=[]
        if slip>5: recs.append("Fast-track critical path, add parallel UAT track")
        if blk>0: recs.append("Resolve critical blocker in 48h, escalate to VP PS")
        if cpi<0.90: recs.append("Freeze non-critical scope, weekly budget review")
        if ms<80: recs.append("Reset milestone baseline with client, daily standup")
        if sent<3.5: recs.append("Executive stakeholder call within 24h")
        if not recs: recs.append("Maintain velocity, proactive risk review")
        
        return {
            'brief': brief,
            'detail': ". ".join(parts) + ".",
            'top_drivers': drivers,
            'recommendations': recs[:3],
            'overrides': overrides,
            'next_steps': recs[:3]
        }
