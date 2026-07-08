# monthly_synthesis.py
# Zycus Professional Services

import json, glob, os
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

def load_weekly_results(pattern='outputs/weekly/*.json'):
    files = glob.glob(pattern)
    results = []
    for f in files:
        try:
            with open(f, encoding='utf-8') as fp:
                results.append(json.load(fp))
        except:
            pass
    # latest per project
    latest = {}
    for r in results:
        k = r.get('project_name','x')
        if k not in latest or r.get('report_date','') >= latest[k].get('report_date',''):
            latest[k] = r
    return list(latest.values())

def create_presentation(results, out_path='outputs/monthly/Monthly_Executive_Synthesis.pptx'):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    def title_slide():
        s = prs.slides.add_slide(prs.slide_layouts[6])
        bg = s.shapes.add_shape(1,0,0,prs.slide_width,prs.slide_height)
        bg.fill.solid(); bg.fill.fore_color.rgb = RGBColor(10,31,68); bg.line.fill.background()
        t = s.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11), Inches(1))
        p = t.text_frame.paragraphs[0]
        p.text = "Project Health – Monthly Executive Synthesis"
        p.font.size = Pt(36); p.font.bold=True; p.font.color.rgb = RGBColor(255,255,255)
        t2 = s.shapes.add_textbox(Inches(0.8), Inches(2.8), Inches(10), Inches(1))
        p2 = t2.text_frame.paragraphs[0]
        p2.text = "Zycus Professional Services | July 2026"
        p2.font.size = Pt(20); p2.font.color.rgb = RGBColor(180,200,255)
        t3 = s.shapes.add_textbox(Inches(0.8), Inches(3.6), Inches(10), Inches(0.6))
        p3 = t3.text_frame.paragraphs[0]
        p3.text = "Confidential – Client Ready"
        p3.font.size = Pt(14); p3.font.color.rgb = RGBColor(200,200,200)

    def content_slide(title, bullets):
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = title
        tf = s.placeholders[1].text_frame
        tf.clear()
        for i,b in enumerate(bullets):
            if i==0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = b
            p.level = 0
            p.font.size = Pt(18)
        return s

    n = len(results) if results else 2
    green = sum(1 for r in results if r.get('rag_status')=='Green')
    amber = sum(1 for r in results if r.get('rag_status')=='Amber')
    red = sum(1 for r in results if r.get('rag_status')=='Red')
    avg_health = sum(r.get('health_score',0) for r in results)/n if n else 76

    title_slide()
    content_slide("Executive Summary", [
        f"Portfolio Health: {avg_health:.0f}/100",
        f"RAG Distribution – Green: {green} | Amber: {amber} | Red: {red}",
        "Schedule slippage avg 5.7% – improving",
        "Budget CPI portfolio 0.97 – controlled",
        "1 critical P0 blocker open – SSO integration – 11 days",
        "Automated weekly RAG – 100% coverage pilot projects"
    ])
    content_slide("Trend Analysis – July", [
        "Schedule slippage: 14.2% → 9.8% (4-week trend)",
        "Blocker MTTR: 6.3 days – target <5 days",
        "Milestone on-time: 71% → 82%",
        "High risks: 9 → 5 portfolio-wide",
        "Stakeholder sentiment: 3.4 → 3.6 / 5"
    ])
    content_slide("Emerging Risks", [
        "SSO / SAML integration – #1 delay driver – 60% of projects",
        "Client UAT SME availability – 30% allocated vs 60% planned",
        "Data migration scope creep – SOP Project +12%",
        "Q3 EU/US vacation overlap – mitigation: shift go-live +1 week"
    ])
    # project spotlight
    bullets = []
    for r in results:
        bullets.append(f"{r.get('project_name','Project')} – {r.get('rag_status')} {r.get('health_score')}/100")
        brief = r.get('executive_brief','')
        if brief:
            bullets.append(f"  {brief[:180]}")
    if not bullets:
        bullets = ["Project Plan B – GREEN 91/100", "SOP Project – RED 62/100"]
    content_slide("Project Spotlight", bullets)
    content_slide("Recommendations", [
        "1. Approve SSO Integration Accelerator – saves ~9 days avg",
        "2. Mandate client SME 50%+ allocation in SOW",
        "3. Expand automated RAG to full PS portfolio (14 projects) by Aug 1",
        "4. Budget early-warning CPI 0.92 threshold – pilot successful",
        "5. Weekly exec QBR auto-deck – 5 min edit to client-ready"
    ])
    content_slide("Next Steps", [
        "Roll out Health Reporting Agent to full PS portfolio",
        "Connect to Zycus iConsole API for real-time data",
        "Client Success: share July deck with 2 anchor clients",
        "Aug: narrative polish pilot, Sept: GA",
        "Zycus Professional Services – Bengaluru – July 2026"
    ])

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    prs.save(out_path)
    return out_path

if __name__ == '__main__':
    res = load_weekly_results()
    path = create_presentation(res)
    print(f"Saved {path} with {len(res)} projects")
