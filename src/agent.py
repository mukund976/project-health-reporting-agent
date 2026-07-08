#!/usr/bin/env python3
# Project Health Reporting Agent
# Zycus Professional Services

import argparse
import sys
import os
import glob
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from data_loader import ProjectDataLoader
from rag_engine import RAGEngine
from report_generator import save_outputs

def process_file(path, engine, loader, out_dir='outputs/weekly', verbose=True):
    if verbose:
        print(f"\nProcessing: {path}")
    metrics = loader.load_project_plan(path)
    result = engine.score(metrics)
    json_path, md_path = save_outputs(metrics, result, out_dir)
    if verbose:
        print(f" -> {metrics['project_name']}")
        print(f" RAG: {result['rag_status']}  Score: {result['health_score']}  Confidence: {result['confidence_pct']}%")
        print(f" {result['executive_brief']}")
        print(f" saved: {json_path}")
    return {**metrics, **result}

def main():
    parser = argparse.ArgumentParser(description='Project Health Reporting Agent - Zycus PS')
    parser.add_argument('filepath', nargs='?', help='Excel project plan')
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--out', default='outputs/weekly')
    parser.add_argument('--schedule', action='store_true')
    parser.add_argument('--config', default='config/rag_weights.yaml')
    args = parser.parse_args()

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    os.chdir(root)

    engine = RAGEngine(args.config)
    loader = ProjectDataLoader()

    if args.schedule:
        import schedule, time
        def job():
            print(f"\n=== Weekly run {datetime.now()} ===")
            for f in glob.glob('sample_data/*.xlsx'):
                try:
                    process_file(f, engine, loader, args.out)
                except Exception as e:
                    print(f"error {f}: {e}")
        schedule.every().monday.at("09:00").do(job)
        schedule.every(1).minutes.do(job)
        job()
        while True:
            schedule.run_pending()
            time.sleep(5)
        return

    files = []
    if args.all:
        files = glob.glob('sample_data/*.xlsx')
    elif args.filepath:
        files = [args.filepath]
    else:
        parser.print_help()
        return

    results = []
    for fp in files:
        try:
            results.append(process_file(fp, engine, loader, args.out))
        except Exception as e:
            print(f"Failed {fp}: {e}")

    if len(results) > 1:
        print("\n--- Portfolio summary ---")
        green = sum(1 for r in results if r['rag_status'] == 'Green')
        amber = sum(1 for r in results if r['rag_status'] == 'Amber')
        red = sum(1 for r in results if r['rag_status'] == 'Red')
        print(f"Green: {green} | Amber: {amber} | Red: {red}")
        avg = sum(r['health_score'] for r in results) / len(results)
        print(f"Portfolio health: {avg:.1f}/100")

    print("\nDone.")

if __name__ == '__main__':
    main()
