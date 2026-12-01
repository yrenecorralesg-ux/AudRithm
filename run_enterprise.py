"""Un comando: QA, ciclos de auditoría, medición preliminar y evidencias."""
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT/'src')]


def main():
    from agent.orchestrator import audit,save_report,environment
    from experiments.enterprise import benchmark,save
    output=ROOT/'logs';output.mkdir(exist_ok=True)
    xml=output/'tests.xml'
    proc=subprocess.run([sys.executable,'-m','pytest','tests','-q',f'--junitxml={xml}'],cwd=ROOT,timeout=120)
    suites=list(ET.parse(xml).getroot().iter('testsuite')) if xml.exists() else []
    qa=dict(environment=environment(),exit_code=proc.returncode,
            **{key:sum(int(s.attrib.get(key,0)) for s in suites) for key in ('tests','failures','errors','skipped')})
    (output/'qa_enterprise.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
    if proc.returncode:return proc.returncode
    report=audit(cycles=2);save_report(report)
    rows,meta=benchmark();save(rows,meta,ROOT/'experiments/enterprise_results')
    false_claims=[r for r in report['records'] if r['evaluation']['decision']=='Rechazado']
    (output/'refuted_generator_claim.json').write_text(json.dumps(false_claims[0] if false_claims else {'status':'Pendiente: ninguna afirmación refutada'},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"QA: {qa['tests']} pruebas; auditoría: {len(report['records'])} hipótesis; medición: {len(rows)} observaciones.")
    return 0

if __name__=='__main__':raise SystemExit(main())
