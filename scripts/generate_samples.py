from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer
ROOT = Path(__file__).resolve().parents[1]
DESTINATIONS = [ROOT / 'outputs' / 'samples', ROOT / 'frontend' / 'public' / 'samples']
GREEN = colors.HexColor('#176B54')
INK = colors.HexColor('#172B26')
MUTED = colors.HexColor('#66766F')
PALE = colors.HexColor('#EFF7F2')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='SampleTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=24, leading=28, textColor=INK, alignment=TA_LEFT, spaceAfter=3))
styles.add(ParagraphStyle(name='SampleSub', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=14, textColor=MUTED, spaceAfter=12))
styles.add(ParagraphStyle(name='SectionHead', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=GREEN, spaceBefore=12, spaceAfter=5, uppercase=True))
styles.add(ParagraphStyle(name='BodyCopy', parent=styles['BodyText'], fontName='Helvetica', fontSize=9.5, leading=14, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name='BulletCopy', parent=styles['BodyText'], fontName='Helvetica', fontSize=9, leading=13, textColor=INK, leftIndent=12, firstLineIndent=-8, spaceAfter=3, bulletIndent=0))
styles.add(ParagraphStyle(name='Module', parent=styles['BodyText'], fontName='Helvetica-Bold', fontSize=9.5, leading=13, textColor=INK, spaceBefore=5, spaceAfter=2))
styles.add(ParagraphStyle(name='Note', parent=styles['BodyText'], fontName='Helvetica-Oblique', fontSize=8, leading=11, textColor=MUTED, spaceBefore=10))

def page_decoration(canvas, document):
    canvas.saveState()
    width, height = letter
    canvas.setFillColor(PALE)
    canvas.rect(0, height - 14, width, 14, stroke=0, fill=1)
    canvas.setFillColor(GREEN)
    canvas.rect(0, height - 14, 112, 14, stroke=0, fill=1)
    canvas.setStrokeColor(colors.HexColor('#E1E8E2'))
    canvas.line(document.leftMargin, 32, width - document.rightMargin, 32)
    canvas.setFont('Helvetica', 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(document.leftMargin, 20, 'SYNTHETIC HACKATHON DEMO DOCUMENT')
    canvas.drawRightString(width - document.rightMargin, 20, 'JobNexus')
    canvas.restoreState()

def make_resume(path):
    story = [Spacer(1, 10), Paragraph('Maya Shah', styles['SampleTitle']), Paragraph('Junior Data Analyst | Synthetic demo profile', styles['SampleSub']), Paragraph('maya.shah@example.test, Portfolio: maya-data.example.test', styles['BodyCopy']), HRFlowable(width='100%', thickness=1, color=colors.HexColor('#E1E8E2'), spaceBefore=5, spaceAfter=7), Paragraph('PROFILE', styles['SectionHead']), Paragraph('Early-career analyst who enjoys turning messy information into clear, useful answers. Built small projects for coursework and a community learning group.', styles['BodyCopy']), Paragraph('PROJECT EXPERIENCE', styles['SectionHead']), Paragraph('Community library lending review', styles['Module'])]
    for line in ['Cleaned a spreadsheet of 1,200 synthetic lending records in Excel using formulas and pivot tables.', 'Wrote SQL queries with filters and joins to compare borrowing patterns across months.', 'Used Python and pandas to tidy dates and check missing values.', 'Built a Tableau dashboard with charts and visual reports for monthly lending trends.', 'Presented the results to a small volunteer team and explained the main findings.']:
        story.append(Paragraph('-  ' + line, styles['BulletCopy']))
    story += [Paragraph('COURSEWORK', styles['SectionHead']), Paragraph('Introduction to data analysis, spreadsheets, SQL, Python programming, and dashboard storytelling.', styles['BodyCopy']), Paragraph('This fictional sample does not prove proficiency or represent a real applicant.', styles['Note'])]
    SimpleDocTemplate(str(path), pagesize=letter, rightMargin=0.72 * inch, leftMargin=0.72 * inch, topMargin=0.55 * inch, bottomMargin=0.62 * inch, title='Synthetic Data Analyst Resume Sample', author='JobNexus demo').build(story, onFirstPage=page_decoration, onLaterPages=page_decoration)

def make_syllabus(path):
    story = [Spacer(1, 10), Paragraph('Data Analytics Foundations', styles['SampleTitle']), Paragraph('Synthetic sample syllabus, 6 modules', styles['SampleSub']), Paragraph('COURSE PURPOSE', styles['SectionHead']), Paragraph('Introduce learners to practical data work through guided exercises and a small end-to-end project.', styles['BodyCopy']), HRFlowable(width='100%', thickness=1, color=colors.HexColor('#E1E8E2'), spaceBefore=5, spaceAfter=7)]
    modules = [('01  Spreadsheets', 'Organize a table, use formulas, check data quality, and summarize results with pivot tables in Excel.'), ('02  SQL basics', 'Select and filter records, sort results, and write simple SQL queries against a relational database. Learners see an introduction to joins.'), ('03  Python for data', 'Use introductory Python programming and pandas to read a table, tidy values, and calculate simple summaries.'), ('04  Charts and dashboards', 'Choose a chart, make a basic data visualization, and build a small dashboard. Describe the main pattern.'), ('05  Communicating findings', 'Prepare a short presentation and explain findings to a non-technical audience.'), ('06  Mini project', 'Use a supplied synthetic dataset to answer one question and present a short report.')]
    for title, body in modules:
        story += [Paragraph(title, styles['Module']), Paragraph(body, styles['BodyCopy'])]
    story.append(Paragraph('This fictional sample is not an accredited curriculum or a statement about employer demand.', styles['Note']))
    SimpleDocTemplate(str(path), pagesize=letter, rightMargin=0.72 * inch, leftMargin=0.72 * inch, topMargin=0.55 * inch, bottomMargin=0.62 * inch, title='Synthetic Course Syllabus Sample', author='JobNexus demo').build(story, onFirstPage=page_decoration, onLaterPages=page_decoration)

def main():
    for folder in DESTINATIONS:
        folder.mkdir(parents=True, exist_ok=True)
        make_resume(folder / 'synthetic_resume.pdf')
        make_syllabus(folder / 'synthetic_syllabus.pdf')
    print('Created two synthetic sample PDFs in outputs/samples and frontend/public/samples.')
if __name__ == '__main__':
    main()
