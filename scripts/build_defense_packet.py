"""Expediente reproducible: Markdown revisable, PDF y anexos de evidencia real."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image

ROOT = Path(__file__).resolve().parents[1]


def build():
    evidence = ROOT/'logs/final_verification'
    qa = json.loads((evidence/'qa_enterprise.json').read_text(encoding='utf-8'))
    audit = json.loads((evidence/'latest_audit.json').read_text(encoding='utf-8'))
    provenance = json.loads((evidence/'clean_clone.json').read_text(encoding='utf-8'))
    counts = Counter(r['classification'] for r in audit['records'])
    bank = ['# Banco de mutantes · evidencia ejecutada', '',
            'Versión auditada: '+provenance['commit']+'. Semilla y plataforma en los metadatos.', '']
    for mutant in ('M01','M02','M03','M04','M05','M06'):
        records = [r for r in audit['records'] if r['hypothesis']['variant'] == mutant]
        detected = next(r for r in records if r['evaluation']['decision'] == 'Rechazado')
        bank += ['## '+mutant+' · '+detected['mutation'],
                 '- Archivo: mutants/mst.py; versión: commit del encabezado.',
                 '- Expectativa: al activar el defecto, rechazar por estructura o costo.',
                 '- Detector observado: '+detected['hypothesis']['id']+'.',
                 '- Entrada: `'+json.dumps(detected['input'],ensure_ascii=False)+'`.',
                 '- Salida: `'+json.dumps(detected['observation'].get('result'),ensure_ascii=False)+'`.',
                 '- Decisión: '+detected['evaluation']['decision']+'; clasificación '+detected['classification']+'.',
                 '- Rechazos en este banco: '+str(sum(r['classification']=='VP' for r in records))+'/'+str(len(records))+'.',
                 '- Certificado y corrección: logs/final_verification/latest_audit.json, mismo hypothesis.id.',
                 '- Revisión humana: comprobar manualmente entrada, defecto y certificado.', '']
    (ROOT/'report/banco_mutantes.md').write_text('\n'.join(bank),encoding='utf-8')
    reproducibility = '\n'.join([
        '# Reproducción desde clon limpio · 03-12-2026', '',
        '- Origen: '+provenance['repository'],
        '- Commit: '+provenance['commit'],
        '- Estado inicial limpio: '+str(provenance['initial_clean']),
        '- Entorno virtual nuevo: '+str(provenance['fresh_venv']),
        '- Comando: `'+provenance['command']+'`.',
        '- Código de salida: '+str(provenance['exit_code'])+'.',
        f"- QA: {qa['tests']} pruebas; {qa['failures']} fallos, {qa['errors']} errores, {qa['skipped']} omitidas.",
        '- Auditoría: '+str(len(audit['records']))+' registros; '+str(dict(counts))+'.',
        '- UI: consultar app_enterprise.json del mismo directorio.',
        '- Dependencias exactas resueltas: requirements-resolved.txt; las directas están fijadas en requirements.txt.',
        '- Plataforma, fecha y hash fuente: qa_enterprise.json y experiments/metadata.json.',
        '- Estado posterior: los comandos regeneran evidencia versionada; consultar git_status_after.txt.',
        '- Los tiempos varían; comparar contrato, veredictos y semillas, no exigir nanosegundos idénticos.',
        '- Esta reproducción corresponde al commit indicado; Docker y documentación de cierre posteriores requieren su propia revisión.', ''])
    (ROOT/'report/evidencia_clon_limpio.md').write_text(reproducibility,encoding='utf-8')
    styles = getSampleStyleSheet()
    font = 'Helvetica'
    windows_font = Path('C:/Windows/Fonts/arial.ttf')
    if windows_font.exists():
        pdfmetrics.registerFont(TTFont('AudArial',str(windows_font)))
        font = 'AudArial'
    styles.add(ParagraphStyle(name='AudBodyFinal',fontName=font,fontSize=10,leading=14,spaceAfter=11,textColor=colors.HexColor('#173e36')))
    styles.add(ParagraphStyle(name='AudTitleFinal',fontName=font,fontSize=21,leading=25,spaceAfter=18,textColor=colors.HexColor('#006b50')))
    styles.add(ParagraphStyle(name='AudNoteFinal',fontName=font,fontSize=8,leading=11,spaceAfter=8,textColor=colors.HexColor('#557267')))
    story=[]
    def para(text,style='AudBodyFinal'):
        story.append(Paragraph(escape(text),styles[style]))
    source=(ROOT/'report/expediente_defensa.md').read_text(encoding='utf-8')
    sections=source.split('\n---\n')
    for index,section in enumerate(sections):
        if index:story.append(PageBreak())
        for block in section.strip().split('\n\n'):
            if block.startswith('# '):
                para('EQUIPO 5 · REVISIÓN TÉCNICA · 03 DIC 2026','AudNoteFinal')
                para(block[2:].replace('\n',' '),'AudTitleFinal')
            else:para(block.replace('\n',' '))
    story.append(PageBreak())
    para('Resultados comprobados del clon limpio','AudTitleFinal')
    para('Commit '+provenance['commit'],'AudNoteFinal')
    para(f"QA: {qa['tests']} pruebas, {qa['failures']} fallos, {qa['errors']} errores. Auditoría: {len(audit['records'])} registros. Clasificación: "+', '.join(f'{k}={counts[k]}' for k in ('VP','FN','VN','FP'))+'.')
    para('Artefactos completos: logs/final_verification/. Evidencia de ejecución distinta de aprobación humana. Dependencias resueltas y estado posterior conservados. El árbol inicial estaba limpio y el entorno virtual se creó para esta reproducción.')
    chart=evidence/'experiments/performance.png'
    if chart.exists():story.append(Image(str(chart),width=17*cm,height=5.23*cm))
    para('Medianas e intervalo intercuartílico del rango medido. Tres familias; cinco tamaños; cinco repeticiones. La dispersión y los datos crudos están anexados al repositorio.','AudNoteFinal')
    para('Lectura crítica: comparar cada familia con su cantidad de aristas; no inferir una pendiente universal. Ni los casos detectados ni la ausencia de FP en este banco constituyen garantía de producción.')
    para('Anexos evaluables sin la web: evidencia_clon_limpio.md, banco_mutantes.md, docs/matriz_final.md, bitacora/consolidada_2026-12-03.md y JSON/CSV/XML originales.','AudNoteFinal')
    target=ROOT/'output/pdf/AudRithm_Expediente_Defensa.pdf'
    target.parent.mkdir(parents=True,exist_ok=True)
    def footer(canvas,doc):
        canvas.setFont(font,8);canvas.setFillColor(colors.HexColor('#557267'))
        canvas.drawString(1.8*cm,1.1*cm,'AudRithm · Evidencia técnica y revisión del equipo')
        canvas.drawRightString(19.2*cm,1.1*cm,str(doc.page))
    SimpleDocTemplate(str(target),pagesize=(21*cm,29.7*cm),leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm).build(story,onFirstPage=footer,onLaterPages=footer)
    print(target)
    print('SHA256',hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':build()
