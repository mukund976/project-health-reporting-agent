#!/bin/bash
# Zycus Project Health Reporting Agent – Weekly Run
cd "$(dirname "$0")"
python3 src/agent.py --all
python3 src/monthly_synthesis.py
echo "✅ Weekly health reports generated: outputs/weekly/"
echo "📊 Monthly deck: outputs/monthly/Monthly_Executive_Synthesis.pptx"
