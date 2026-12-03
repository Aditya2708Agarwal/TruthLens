from pathlib import Path
import math
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(r"C:\Users\LENOVO\OneDrive\Desktop\major")
WORK=ROOT/"report_work"
TEMPLATE=Path(r"C:\Users\LENOVO\Downloads\Third_Project_Presentation_schedule_7th_Sem_2026-27\1-Outer Cover Page-CSE.docx")
OUT=ROOT/"TruthLens_Project_Report.docx"
TITLE="TruthLens: An Evidence Grounded Claim Verification and Hallucination Detection System for Large Language Models"
STUDENTS=[("Aditya Agarwal","2300320120014"),("Aditya Kumar Rohila","2300320120020"),("Ananya Garg","2300320120042")]
GUIDE="Dr. Somya Srivastava"

def font(run,size=12,bold=None,italic=None):
    run.font.name="Times New Roman"; run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"),"Times New Roman"); run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"),"Times New Roman"); run.font.size=Pt(size); run.font.color.rgb=RGBColor(0,0,0)
    if bold is not None: run.bold=bold
    if italic is not None: run.italic=italic

def margins(cell,top=90,start=100,bottom=90,end=100):
    pr=cell._tc.get_or_add_tcPr(); mar=pr.first_child_found_in("w:tcMar")
    if mar is None: mar=OxmlElement("w:tcMar"); pr.append(mar)
    for k,v in (("top",top),("start",start),("bottom",bottom),("end",end)):
        e=mar.find(qn("w:"+k))
        if e is None: e=OxmlElement("w:"+k); mar.append(e)
        e.set(qn("w:w"),str(v)); e.set(qn("w:type"),"dxa")

def borders(table):
    pr=table._tbl.tblPr; b=pr.first_child_found_in("w:tblBorders")
    if b is None: b=OxmlElement("w:tblBorders"); pr.append(b)
    for edge in ("top","left","bottom","right","insideH","insideV"):
        e=b.find(qn("w:"+edge))
        if e is None: e=OxmlElement("w:"+edge); b.append(e)
        e.set(qn("w:val"),"single"); e.set(qn("w:sz"),"4"); e.set(qn("w:color"),"D9D9D9")

def page_field(section,fmt,start):
    section.footer.is_linked_to_previous=False
    p=section.footer.paragraphs[0]; p.clear(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(); font(r,10)
    fld=OxmlElement("w:fldSimple"); fld.set(qn("w:instr"),"PAGE")
    rr=OxmlElement("w:r"); rp=OxmlElement("w:rPr"); rf=OxmlElement("w:rFonts"); rf.set(qn("w:ascii"),"Times New Roman"); rf.set(qn("w:hAnsi"),"Times New Roman"); rp.append(rf); rr.append(rp)
    tx=OxmlElement("w:t"); tx.text="2" if fmt=="lowerRoman" else "1"; rr.append(tx); fld.append(rr); p._p.append(fld)
    pg=section._sectPr.find(qn("w:pgNumType"))
    if pg is None: pg=OxmlElement("w:pgNumType"); section._sectPr.append(pg)
    pg.set(qn("w:fmt"),fmt); pg.set(qn("w:start"),str(start))

def config(section,cover=False):
    section.page_width=Inches(8.2677); section.page_height=Inches(11.6929)
    section.top_margin=Inches(1 if cover else .94); section.bottom_margin=Inches(1 if cover else .78)
    section.left_margin=Inches(1 if cover else 1.37); section.right_margin=Inches(1 if cover else .78)
    section.header_distance=Inches(.35); section.footer_distance=Inches(.35)

def body(doc,text="",align=WD_ALIGN_PARAGRAPH.JUSTIFY,after=6,before=0):
    p=doc.add_paragraph(); p.alignment=align; p.paragraph_format.space_before=Pt(before); p.paragraph_format.space_after=Pt(after); p.paragraph_format.line_spacing=1.15; p.paragraph_format.keep_together=True
    if text: font(p.add_run(text),12)
    return p

def head(doc,text,level=1,page=False):
    if page: doc.add_page_break()
    p=doc.add_paragraph(style=f"Heading {level}"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER if level==1 else WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.keep_with_next=True; p.paragraph_format.space_before=Pt(6); p.paragraph_format.space_after=Pt(12 if level==1 else 5); p.paragraph_format.line_spacing=1.0
    font(p.add_run(text),14 if level==1 else 12,bold=True); return p

def sub(doc,num,title,text):
    head(doc,f"{num} {title}",2); body(doc,text)

def caption(doc,text):
    p=body(doc,text,WD_ALIGN_PARAGRAPH.CENTER,after=8)
    for r in p.runs: font(r,10)

def table(doc,headers,rows,widths=None,size=9.5):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False; borders(t)
    for j,v in enumerate(headers):
        c=t.rows[0].cells[j]; c.text=str(v); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(c)
        sh=OxmlElement("w:shd"); sh.set(qn("w:fill"),"D9EAF7"); c._tc.get_or_add_tcPr().append(sh)
    repeat=OxmlElement("w:tblHeader"); repeat.set(qn("w:val"),"true"); t.rows[0]._tr.get_or_add_trPr().append(repeat)
    allrows=[headers]+rows
    for ri,row in enumerate(allrows):
        cells=t.rows[0].cells if ri==0 else t.add_row().cells
        for j,val in enumerate(row):
            if ri: cells[j].text=str(val)
            if widths: cells[j].width=Inches(widths[j]); t.columns[j].width=Inches(widths[j])
            cells[j].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(cells[j])
            if ri>0 and ri%2==0:
                sh=OxmlElement("w:shd"); sh.set(qn("w:fill"),"F4F8FB"); cells[j]._tc.get_or_add_tcPr().append(sh)
            for p in cells[j].paragraphs:
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 or len(str(val))>24 else WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
                for r in p.runs: font(r,size,bold=(ri==0))
    body(doc,"",after=2); return t

def set_defaults(doc):
    for name in ("Normal","Heading 1","Heading 2","Heading 3","List Number"):
        if name not in [s.name for s in doc.styles]:
            doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
        s=doc.styles[name]; s.font.name="Times New Roman"; s.font.color.rgb=RGBColor(0,0,0); s._element.rPr.rFonts.set(qn("w:ascii"),"Times New Roman"); s._element.rPr.rFonts.set(qn("w:hAnsi"),"Times New Roman")
    doc.styles["Normal"].font.size=Pt(12)

def replace_keep(p,text):
    runs=[r for r in p.runs if not r._element.xpath(".//w:drawing|.//w:pict")]
    if not runs: p.add_run(text); return
    runs[0].text=text
    for r in runs[1:]: r.text=""

def diagram(path,title,boxes,arrows,subtitle):
    im=Image.new("RGB",(1500,850),"white"); d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",29); h=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",36)
    except: f=h=ImageFont.load_default()
    d.text((750,35),title,font=h,fill="#111827",anchor="ma"); d.text((750,82),subtitle,font=f,fill="#374151",anchor="ma")
    for x,y,w,hh,label,fillc in boxes:
        d.rounded_rectangle((x,y,x+w,y+hh),radius=18,fill=fillc,outline="#334155",width=3)
        lines=label.split("\n"); y0=y+hh//2-(len(lines)-1)*18
        for i,line in enumerate(lines): d.text((x+w//2,y0+i*38),line,font=f,fill="#111827",anchor="mm")
    for x1,y1,x2,y2 in arrows:
        d.line((x1,y1,x2,y2),fill="#475569",width=5); a=math.atan2(y2-y1,x2-x1); L=18
        d.polygon([(x2,y2),(x2-L*math.cos(a-.45),y2-L*math.sin(a-.45)),(x2-L*math.cos(a+.45),y2-L*math.sin(a+.45))],fill="#475569")
    im.save(path)

arch=WORK/"architecture.png"
diagram(arch,"TruthLens Application Architecture",[
 (40,240,240,165,"Question + response","#E0F2FE"),(335,240,250,165,"React / Vinext\nuser interface","#EDE9FE"),
 (640,240,250,165,"Express API\nclaims + reports","#FEF3C7"),(945,130,245,160,"FastAPI\nretrieval + NLI","#DCFCE7"),
 (945,390,245,160,"MongoDB\nreport history","#FCE7F3"),(1240,130,220,160,"LangSearch\noptional web","#F1F5F9"),
 (1240,390,220,160,"15 curated\npassages","#F1F5F9")],
 [(280,322,335,322),(585,322,640,322),(890,292,945,210),(890,355,945,470),(1190,210,1240,210),(1240,470,1190,292)],
 "Published fusion experiment is separate from this application runtime.")
flow=WORK/"workflow.png"
diagram(flow,"Claim Verification Workflow",[
 (35,265,220,145,"Paste response\n+ optional question","#E0F2FE"),(310,265,220,145,"Extract up to\n20 statements","#EDE9FE"),
 (585,265,220,145,"Retrieve and rank\nrelevant passages","#FEF3C7"),(860,135,240,145,"NLI: entailment,\ncontradiction, neutral","#DCFCE7"),
 (860,395,240,145,"Search unresolved\nclaims (optional)","#F1F5F9"),(1190,265,260,145,"Claim report,\nscore and evidence","#FCE7F3")],
 [(255,337,310,337),(530,337,585,337),(805,300,860,207),(805,372,860,467),(1100,207,1190,300),(1100,467,1190,372)],
 "Claims with weak or conflicting evidence remain uncertain.")

doc=Document(TEMPLATE); set_defaults(doc); config(doc.sections[0],True)
coverps=doc.paragraphs
cover_repls={0:TITLE,1:"A Project Report",2:"Submitted in partial fulfilment of the requirement for the degree of",3:"BACHELOR OF TECHNOLOGY",4:"in",5:"Computer Science and Engineering",6:"Submitted by:",
 7:f"{STUDENTS[0][0]} ({STUDENTS[0][1]})",8:f"{STUDENTS[1][0]} ({STUDENTS[1][1]})",9:f"{STUDENTS[2][0]} ({STUDENTS[2][1]})",
 11:"Under the Supervision of:",12:GUIDE,13:"Project Guide",14:"Department of CSE",15:"Department of Computer Science and Engineering",17:"ABES Engineering College",18:"19th Km Stone, NH-09, Ghaziabad (U.P.)",19:"Academic Session 2026-27"}
for i,v in cover_repls.items(): replace_keep(coverps[i],v)
for r in coverps[0].runs: font(r,14,bold=True)
for i in (7,8,9):
    for r in coverps[i].runs: font(r,10.5,bold=True)

# Front matter uses the supplied sequence and Roman page numbering.
front=doc.add_section(WD_SECTION.NEW_PAGE); config(front); page_field(front,"lowerRoman",2)
head(doc,"DECLARATION")
body(doc,"We hereby declare that this project report entitled “"+TITLE+"” is our own work, prepared for the Bachelor of Technology degree in Computer Science and Engineering. To the best of our knowledge, the report accurately distinguishes the implemented TruthLens application from the research experiment reported in the associated paper. Material drawn from published work is acknowledged through IEEE-style citations. This report has not been submitted, in whole or in part, for another degree or diploma.")
for name,roll in STUDENTS: body(doc,f"Signature: ______________________________   Name: {name}   Roll No.: {roll}   Date: ______________",WD_ALIGN_PARAGRAPH.LEFT,after=11)
head(doc,"CERTIFICATE",page=True)
body(doc,"This is to certify that the project report entitled “"+TITLE+"”, submitted by "+", ".join(f"{n} ({r})" for n,r in STUDENTS)+" in partial fulfilment of the requirements for the award of the Bachelor of Technology degree in Computer Science and Engineering, Dr. A.P.J. Abdul Kalam Technical University, is a record of the work carried out by the students under my supervision. The matter embodied in this report has been reviewed for academic submission.")
body(doc,"Date: ______________________________",WD_ALIGN_PARAGRAPH.LEFT,before=105)
body(doc,"(Supervisor Signature)",WD_ALIGN_PARAGRAPH.RIGHT,after=4); body(doc,f"Name: {GUIDE}",WD_ALIGN_PARAGRAPH.RIGHT,after=4)
body(doc,"Designation: Project Guide",WD_ALIGN_PARAGRAPH.RIGHT,after=4); body(doc,"Department of Computer Science and Engineering",WD_ALIGN_PARAGRAPH.RIGHT,after=4); body(doc,"ABES Engineering College, Ghaziabad",WD_ALIGN_PARAGRAPH.RIGHT)
head(doc,"ACKNOWLEDGEMENT",page=True)
body(doc,f"We express our sincere gratitude to our project guide, {GUIDE}, Department of Computer Science and Engineering, ABES Engineering College, for guidance and feedback during the development and evaluation of TruthLens.")
body(doc,"We thank the Head of the Department, Professor (Dr.) Pankaj Kumar Sharma, and the faculty members of the Department of Computer Science and Engineering for their support. We also acknowledge the authors and maintainers of the datasets, models, software libraries and publications cited in this report.")
for name,roll in STUDENTS: body(doc,f"Signature: __________________________  {name}  ({roll})",WD_ALIGN_PARAGRAPH.LEFT,after=8)
head(doc,"ABSTRACT",page=True)
abstract=("Large language models can produce fluent answers containing a mixture of correct, incorrect and unsupported statements. TruthLens is an evidence-grounded application that helps a reader inspect such answers claim by claim. The current application accepts an optional question and an AI-generated response, extracts checkable statements, retrieves semantically related passages from a small curated corpus, and can search the web through LangSearch for claims that remain unresolved. A DeBERTa natural language inference model compares a candidate claim with each passage and assigns supported, contradicted or uncertain only when the evidence and model scores meet explicit thresholds. The report stores the original input, claim verdicts, evidence and retrieval metadata in MongoDB and presents a supported-share score, evidence passages and an evidence-filtered response. Uncertain statements are labelled rather than treated as false; contradicted statements are removed from the filtered response. The software prototype currently has 15 curated passages and relies on optional live search to broaden topic coverage. It is not a universal knowledge base, and its score is not a calibrated probability that an entire answer is true. Separately, the associated research paper reports a supervised fusion experiment combining evidence features with sampling-consistency features on the WikiBio GPT-3 hallucination benchmark. In pooled retrieval it reports AUPRC values of 93.07 for nonfactual sentences, 48.86 for major inaccuracies and 74.45 for factual sentences. Those benchmark results belong to the paper’s experimental detector and are not measured performance of the current web application.")
body(doc,abstract); body(doc,"Keywords: Large language models, hallucination detection, claim verification, information retrieval, natural language inference, uncertainty estimation.",WD_ALIGN_PARAGRAPH.LEFT,before=8)
head(doc,"TABLE OF CONTENTS",page=True)
toc_items=["DECLARATION","CERTIFICATE","ACKNOWLEDGEMENT","ABSTRACT","LIST OF TABLES","LIST OF FIGURES","LIST OF SYMBOLS","LIST OF ABBREVIATIONS",
"CHAPTER 1  INTRODUCTION","1.1 Problem Background","1.2 Problem Statement and Motivation","1.3 Objectives","1.4 Scope","1.5 Contributions and Report Organization",
"CHAPTER 2  LITERATURE REVIEW","2.1 Hallucination and Claim-Level Evaluation","2.2 Evidence Retrieval and NLI","2.3 Sampling Consistency and Uncertainty","2.4 Research Gap",
"CHAPTER 3  METHODOLOGY","3.1 System Requirements and Design","3.2 Claim Extraction","3.3 Evidence Retrieval","3.4 NLI Verdict and Abstention","3.5 Scoring, Reporting and Storage","3.6 Research Experiment","3.7 Privacy and Failure Handling",
"CHAPTER 4  RESULT AND DISCUSSION","4.1 Published Benchmark Results","4.2 Research Findings","4.3 Implemented Application","4.4 Limits and Evaluation Needs",
"CHAPTER 5  CONCLUSION AND FUTURE SCOPE","5.1 Conclusion","5.2 Future Scope","REFERENCES","PUBLICATION DETAILS","APPENDIX A  PROJECT WORKFLOW"]
t=doc.add_table(rows=0,cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
for gi,group in enumerate((toc_items[:19],toc_items[19:])):
    if gi: doc.add_page_break()
    if gi:
        t=doc.add_table(rows=0,cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    for label in group:
        c=t.add_row().cells; c[0].text=label; c[1].text="__PAGE__"; c[0].width=Inches(5.8); c[1].width=Inches(.7)
        for cell in c:
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
                for r in p.runs: font(r,10,bold=label.startswith("CHAPTER") or label in {"REFERENCES","PUBLICATION DETAILS"})
head(doc,"LIST OF TABLES",page=True)
for item in ["Table 2.1: Summary of selected related work","Table 3.1: Current application components","Table 3.2: Evidence verdict rules","Table 4.1: WikiBio GPT-3 benchmark composition","Table 4.2: Reported AUPRC results from the research paper","Table 4.3: Pooled-setting feature ablation results"]:
    p=body(doc,item+"     __PAGE__",WD_ALIGN_PARAGRAPH.LEFT,after=6)
head(doc,"LIST OF FIGURES",page=True)
for item in ["Figure 3.1: TruthLens application architecture","Figure 3.2: Claim verification workflow"]:
    body(doc,item+"     __PAGE__",WD_ALIGN_PARAGRAPH.LEFT,after=6)
head(doc,"LIST OF SYMBOLS",page=True)
table(doc,["Symbol","Meaning"],[
("N","Total number of extracted claims in the response"),
("N_s","Number of claims labelled supported"),
("N_c","Number of claims labelled contradicted"),
("N_u","Number of claims labelled uncertain"),
("S","Supported share, calculated as 100 × N_s / N when a decisive verdict exists"),
("r","Cosine-similarity retrieval relevance between a claim and passage"),
("p_e","NLI entailment probability for a claim-evidence pair"),
("p_c","NLI contradiction probability for a claim-evidence pair"),
("p_n","NLI neutral probability for a claim-evidence pair")],[1.3,5.2],10)
head(doc,"LIST OF ABBREVIATIONS",page=True)
table(doc,["Abbreviation","Meaning"],[
("API","Application Programming Interface"),("AUPRC","Area Under the Precision-Recall Curve"),("AUROC","Area Under the Receiver Operating Characteristic Curve"),
("BERT","Bidirectional Encoder Representations from Transformers"),("ECE","Expected Calibration Error"),("FEVER","Fact Extraction and VERification"),
("LLM","Large Language Model"),("NLI","Natural Language Inference"),("NLP","Natural Language Processing"),
("RAG","Retrieval-Augmented Generation"),("UQLM","Uncertainty Quantification for Language Models"),("UI","User Interface")],[1.4,5.1],10)

main=doc.add_section(WD_SECTION.NEW_PAGE); config(main); page_field(main,"decimal",1)
head(doc,"CHAPTER 1"); head(doc,"INTRODUCTION")
sub(doc,"1.1","Problem Background","Large language models (LLMs) are used to draft explanations, summaries and answers. Their output can be fluent while mixing correct details with factual errors or unsupported claims. Whole-answer labels hide this mixture: one false sentence does not make every sentence false, and a generally correct answer can still contain a consequential error. Sentence- and claim-level verification makes it possible to identify which statements have evidence, which conflict with it and which cannot yet be resolved [1], [5], [7].")
sub(doc,"1.2","Problem Statement and Motivation","TruthLens addresses the practical problem of checking AI-generated factual text without requiring readers to locate evidence and compare every statement manually. A verification system must connect a claim to a relevant passage, distinguish support from contradiction, and abstain when retrieved evidence is missing, weak or conflicting. The system should expose its sources and reasoning signals so that users can review judgments instead of treating a model output as a fact oracle.")
sub(doc,"1.3","Objectives","The project objectives are to extract checkable statements from a pasted LLM response; retrieve relevant passages from a curated collection and, where configured, live web search; apply NLI to compare claim and evidence; present supported, contradicted and uncertain verdicts with source context; calculate a transparent supported share; and store reports for later review. These objectives follow the project synopsis while reflecting functions currently implemented in the application.")
sub(doc,"1.4","Scope","The current prototype focuses on English text and factual claims. General mode searches the local curated collection and can request LangSearch results for unresolved claims. Research / Academic mode restricts web retrieval to selected scholarly domains. The app extracts sentence-like statements and handles simple tab-separated tables; it is not a complete atomic fact extractor. Each analysis accepts up to 20 candidate statements. Uploaded-source ingestion, user accounts, image/audio/code checks, automatic correction, and broad cross-domain validation are outside the current implementation.")
sub(doc,"1.5","Contributions and Report Organization","The project delivers a modular web application that combines retrieval, NLI, abstention, report history and a claim-inspection interface. The associated paper contributes a separate benchmark study of evidence and sampling-consistency feature fusion [24]. Chapter 2 reviews prior work; Chapter 3 describes the two system tracks and their methods; Chapter 4 reports the paper’s benchmark results and documents the application prototype; Chapter 5 summarizes conclusions and future development.")

head(doc,"CHAPTER 2",1,True); head(doc,"LITERATURE REVIEW")
sub(doc,"2.1","Hallucination and Claim-Level Evaluation","Hallucination detection includes uncertainty-based methods that inspect variation across multiple answers and evidence-based methods that compare output claims with external text. SelfCheckGPT uses stochastic generations as a zero-resource signal [1], while semantic entropy groups answers by meaning to avoid treating paraphrases as disagreement [2], [3]. These methods can detect unstable answers but may miss a false statement that the model repeats consistently.")
sub(doc,"2.2","Evidence Retrieval and NLI","Fact verification commonly separates retrieval from inference. FEVER established a large claim-verification benchmark with support, refutation and insufficient-information labels [6]. FActScore evaluates long-form generations by decomposing them into atomic facts and checking each fact against a knowledge source [5]. VeriScore emphasizes verifiable claims in long text [7]. In a retrieval-based pipeline, relevance alone is insufficient: a passage can be topically similar without supporting a claim. NLI offers entailment, contradiction and neutral labels for a premise-hypothesis pair; the verdict still depends on the retrieved text being relevant and sufficiently reliable [19], [20].")
sub(doc,"2.3","Sampling Consistency and Uncertainty","Sampling methods estimate whether model generations agree. Their signal is uncertainty, not independent factual evidence; repeated agreement can coexist with a shared error [1]–[4]. UQLM provides a toolkit for uncertainty scoring and can complement evidence checks, but a consistency score does not establish that a claim is factually correct [16]. TruthLens therefore treats optional UQLM output as a separate signal rather than allowing it to override evidence verdicts.")
sub(doc,"2.4","Research Gap","Prior methods reveal complementary weaknesses. Evidence retrieval can fail because the relevant source is absent, while sampling consistency can fail when a model confidently repeats an error. The research paper studies whether a small supervised fusion of evidence and sampling features improves sentence-level detection without a large language model judge at detection time. The current application takes a practical evidence-first approach with optional live retrieval; its runtime does not yet implement the paper’s trained five-feature fusion model.")
doc.add_page_break()
body(doc,"Table 2.1 summarizes selected literature and the design implication for TruthLens.",after=4); caption(doc,"Table 2.1: Summary of selected related work")
table(doc,["Reference","Method","Contribution","Limitation relevant here"],[
("[1] Manakul et al., 2023","SelfCheckGPT sampling and NLI consistency","Detects inconsistency without retrieval","Repeated errors may look consistent"),
("[2], [3] Farquhar et al.; Kuhn et al.","Semantic entropy over meaning clusters","Captures disagreement across paraphrases","Needs multiple generations; not evidence"),
("[5] Min et al., 2023","FActScore atomic facts against Wikipedia","Fine-grained factual precision","Knowledge source and decomposition constrain coverage"),
("[6] Thorne et al., 2018","FEVER retrieval and claim labels","Large supervised fact-verification benchmark","Wikipedia-derived claim distribution"),
("[7] Song et al., 2024","VeriScore verifiable-claim evaluation","Avoids assuming all text is checkable","Retrieval quality remains important"),
("[10] Tang et al., 2024","MiniCheck document-grounded factuality","Efficient grounding checks","Requires a grounding document"),
("[11] Zha et al., 2023","AlignScore alignment model","Measures context-answer alignment","Does not retrieve missing evidence"),
("[16] Bouchard et al., 2026","UQLM uncertainty toolkit","Offers modular uncertainty scoring","Uncertainty is not an external fact check")],[1.15,1.7,1.65,2.0],8.5)

head(doc,"CHAPTER 3",1,True); head(doc,"METHODOLOGY")
sub(doc,"3.1","System Requirements and Design","TruthLens is implemented as a web application with a React/Vinext and TypeScript interface, an Express API, MongoDB report storage, and a Python FastAPI service for retrieval and inference. The interface sends the response and optional question to the API. The API validates input, extracts candidate claims, calls the ML service, assembles the report and persists it. The ML service loads sentence-transformer and NLI models, ranks curated passages and optionally uses LangSearch.")
body(doc,"As shown in Figure 3.1, the current application runtime and the published research experiment are distinct. The runtime uses explicit evidence thresholds and abstention; the paper’s reported supervised fusion is an offline experimental detector trained and evaluated on WikiBio.")
p=body(doc,"",WD_ALIGN_PARAGRAPH.CENTER,after=2); p.add_run().add_picture(str(arch),width=Inches(5.2)); caption(doc,"Figure 3.1: TruthLens application architecture")
body(doc,"Table 3.1 lists the current software components and their responsibilities.",after=4); caption(doc,"Table 3.1: Current application components")
table(doc,["Component","Responsibility"],[
("React / Vinext, TypeScript, Tailwind","Input form, navigation, report summary, claim details and source evidence"),
("Express / Node.js","Request validation, sentence-level extraction, ML orchestration, report API"),
("MongoDB / Mongoose","Persistent report records and paginated report history"),
("FastAPI / Python","Semantic retrieval, NLI inference, verdict logic and optional UQLM adapter"),
("Sentence Transformers","Dense embeddings using all-MiniLM-L6-v2 by default"),
("Hugging Face Transformers","DeBERTa-v3 MNLI/FEVER/ANLI NLI classifier by default"),
("LangSearch","Optional web search for locally unresolved claims; scholarly-domain filtering in academic mode")],[2.2,4.3],9)
sub(doc,"3.2","Claim Extraction","The Express service divides each response line into sentences with the JavaScript sentence segmenter and further separates semicolon-delimited statements. It trims list markers, skips short fragments and common headings, and has special handling for tab-separated rows with subject, period and conditions. It preserves input character positions so claims can be mapped back to the original answer. The baseline is not a semantic atomizer: a compound sentence may contain several factual propositions but still be checked as one candidate. The service rejects inputs producing more than 20 checkable statements rather than silently omitting the remainder.")
sub(doc,"3.3","Evidence Retrieval","The curated collection contains 15 passages covering BERT and Transformer papers, FEVER, and selected India Meteorological Department season facts. The ML service embeds each passage and the claim with sentence-transformers/all-MiniLM-L6-v2 and ranks candidates by cosine similarity. It filters low matches, considers up to three local passages, and applies topic filtering for the available India-season passages. In general mode, unresolved claims can trigger LangSearch when a server-side API key is configured. Each query requests up to five pages and up to 3,000 characters per page; retrieved text is chunked to about 850 characters before ranking and NLI. Research / Academic mode restricts results to configured scholarly hosts. Search results are candidate evidence, not independently authenticated facts.")
sub(doc,"3.4","NLI Verdict and Abstention","For every claim-passage pair, the NLI classifier returns entailment, contradiction and neutral probabilities. The application assigns a decisive verdict only to sufficiently relevant evidence with a strong NLI result and margin over competing labels. If relevant evidence supports and contradicts a claim with similar weighted strength, the system abstains as uncertain. The decision thresholds and outcomes in Table 3.2 are implementation rules, not calibrated probabilities of truth.")
body(doc,"Table 3.2 presents the decision logic used by the current service.",after=4); caption(doc,"Table 3.2: Evidence verdict rules")
table(doc,["Stage","Rule in current code","Effect"],[
("Candidate retrieval","Cosine similarity at least 0.28","Passage remains eligible for comparison"),
("Verdict relevance gate","Passage relevance at least 0.34","Below gate: passage cannot decide verdict"),
("Support / contradiction gate","NLI label probability at least 0.70 and at least 0.20 above other labels","Candidate decisive support or contradiction"),
("Conflicting evidence","Opposite weighted verdicts within 0.08 of the best","Return uncertain"),
("No decisive passage","No evidence passes both gates","Return uncertain")],[1.6,2.7,2.2],9)
sub(doc,"3.5","Scoring, Reporting and Storage","The report’s supported share is the number of supported extracted claims divided by the total number of extracted claims, multiplied by 100 and rounded to a whole percentage. Uncertain claims remain in the denominator; they are not counted as contradictions. If every claim is uncertain, the score is unavailable rather than shown as zero. This measure is an evidence-coverage ratio, not a calibrated probability that the whole response is true. The report includes the original question and response, mode, timestamp, model identifiers, retrieval status, per-claim explanations and evidence. MongoDB stores reports; there is no user-account isolation in the current prototype.")
sub(doc,"3.6","Research Experiment","The associated paper [24] evaluates a separate sentence-level detector. It combines three evidence features—retrieval gap, best entailment and strongest contradiction—with two sampling-consistency features in a standardized logistic regression. Retrieval uses all-MiniLM-L6-v2 embeddings and NLI uses a DeBERTa-v3 model. The source dataset is WikiBio GPT-3 hallucination [1], [17]: 238 biography passages, 1,908 annotated sentences and 20 stochastic answers per passage. The paper evaluates oracle and pooled retrieval with five-fold passage-grouped cross-validation, seed 42, and passage-level bootstrap resampling. The learned fusion model and benchmark scores are not currently called by the web app.")
sub(doc,"3.7","Privacy and Failure Handling","The LangSearch API key is read on the Python server from the environment or project-local .env file; it is not exposed to browser code. When live search is enabled, unresolved claim text and sometimes a short original question are sent to the provider. Users should not submit confidential text unless that transfer is acceptable. If LangSearch is missing or fails, the system retains the local result and does not turn missing evidence into contradiction. If model inference or database persistence fails, the API returns a service-unavailable response. Optional UQLM is disabled unless its dependencies and an OpenAI API key are configured; its consistency score is displayed separately.")
doc.add_page_break()
body(doc,"Figure 3.2 summarizes the current analysis path from user input to a stored report.",after=4)
p=body(doc,"",WD_ALIGN_PARAGRAPH.CENTER,after=2); p.add_run().add_picture(str(flow),width=Inches(6.1)); caption(doc,"Figure 3.2: Claim verification workflow")

head(doc,"CHAPTER 4",1,True); head(doc,"RESULT AND DISCUSSION")
sub(doc,"4.1","Published Benchmark Results","The published research paper [24] reports results on the WikiBio GPT-3 hallucination benchmark [1], [17]. It contains 238 generated passages with 1,908 labelled sentences: 516 accurate, 631 minor inaccurate and 761 major inaccurate. Each passage has 20 stochastic answers. The paper reports AUPRC multiplied by 100 for three tasks. Table 4.1 gives the class counts; Table 4.2 reproduces the reported AUPRC comparison from the supplied paper.")
body(doc,"The dataset composition is summarized in Table 4.1.",after=4); caption(doc,"Table 4.1: WikiBio GPT-3 benchmark composition")
table(doc,["Sentence class","Count","Share"],[("Accurate","516","27.0%"),("Minor inaccurate","631","33.1%"),("Major inaccurate","761","39.9%"),("Total","1,908","100.0%")],[2.8,1.5,1.5],10)
body(doc,"The reported AUPRC values are summarized in Table 4.2. All entries are copied from the supplied paper; they measure its research detector, not the current application.",after=4); caption(doc,"Table 4.2: Reported AUPRC results from the research paper")
table(doc,["Method","NonFact","NonFact*","Factual"],[
("Random baseline","72.96","29.72","27.04"),("SelfCheck NLI","90.65","34.97","62.10"),
("Uncertainty branch","91.66","36.34","69.43"),("Evidence branch, oracle retrieval","90.39","44.53","70.47"),
("TruthLens fusion, oracle retrieval","94.19","47.94","76.92"),("Evidence branch, pooled retrieval","84.03","40.71","64.43"),
("TruthLens fusion, pooled retrieval","93.07","48.86","74.45"),("SelfCheckGPT NLI, published comparator","92.50","45.17","66.08")],[2.9,1.0,1.0,1.2],9)
body(doc,"NonFact treats minor and major inaccuracies as positive; NonFact* treats only major inaccuracies as positive and omits 32 passages described as wholly hallucinated in the paper; Factual treats accurate sentences as positive. These tasks have different positive classes and should not be collapsed into one accuracy score. The paper also reports a pooled NonFact AUROC of 85.52 for TruthLens fusion, compared with 80.24 for SelfCheck NLI.")
sub(doc,"4.2","Research Findings","In the pooled retrieval setting, the paper reports that the fused model exceeds its SelfCheck NLI baseline by 2.42 AUPRC points on NonFact (93.07 versus 90.65), 13.89 on NonFact* (48.86 versus 34.97), and 12.35 on Factual (74.45 versus 62.10). The research study reports grouped five-fold evaluation and paired passage bootstrap comparisons. The paper attributes complementarity to retrieval gap being more responsive to major fabrications, while sampling consistency separates correct from incorrect statements. These are findings for the benchmark and protocol reported in the paper; transfer to new domains or generators is not established.")
body(doc,"Table 4.3 summarizes selected pooled-setting feature ablations from the paper. The values are AUPRC after removing one feature and should be interpreted within the same benchmark and training protocol.",after=4); caption(doc,"Table 4.3: Pooled-setting feature ablation results")
table(doc,["Feature removed / model","Weight","NonFact AUPRC"],[
("Sampling score","0.823","90.01"),("Best entailment feature","0.594","92.93"),("Retrieval gap","0.540","92.64"),
("Strongest contradiction","0.211","93.10"),("Neutral feature","0.504","92.72"),("All five features","—","93.07")],[2.8,1.4,1.6],9.5)
sub(doc,"4.3","Implemented Application","The current software prototype supports text submission, optional question context, General and Research / Academic modes, claim-level verdicts, source detail inspection, evidence-filtered response display, supported-share scoring, copy actions, report retrieval and report history. Its 15 local passages give specific coverage of BERT, Transformers, FEVER and selected India weather-season statements. LangSearch can broaden retrieval to additional topics when configured, but it cannot guarantee coverage or source quality. The application conservatively labels claims uncertain when evidence is absent, weak or conflicting.")
body(doc,"Functional behavior is intentionally narrower than the synopsis’s initial target in several places. Claim extraction is sentence-oriented rather than fully atomic; the current filtered response removes contradicted statements and labels uncertain ones but does not generate corrected statements. Uploaded-source ingestion, user-specific report access, and the trained research fusion model are not implemented in the live app. UQLM is optional and separate from evidence scoring.")
sub(doc,"4.4","Limits and Evaluation Needs","The published experiment is based on one biography benchmark, one generator family and Wikipedia-based retrieval. It does not establish performance on arbitrary domains. The current application has a small curated corpus and depends on search results and model thresholds; retrieval similarity is not source truth, and NLI may make mistakes. The supported share is not calibrated. The application has not been evaluated here with a labelled, domain-diverse test set, so its own precision, recall, F1, calibration and latency remain to be measured. Tables 4.1–4.3 are paper-reported results, not new measurements performed for this report.")
body(doc,"A future evaluation should assemble claim-evidence pairs from several domains and have independent reviewers label support, contradiction or insufficient evidence. Splits should keep documents or topics separate between training and test data to reduce leakage. Reporting should include per-class precision and recall, macro F1, a confusion matrix and calibration error, together with retrieval recall at k, source diversity, latency and provider-call counts. Results should be compared for local-only retrieval and local retrieval plus web search, with NLI thresholds and model versions recorded.")
body(doc,"The project should also assess difficult cases separately: claims with multiple factual parts, time-sensitive claims, conflicting credible sources, low-quality pages, and correct statements for which no passage is retrieved. These cases test whether the system abstains appropriately. User-facing evaluation should ask reviewers whether evidence passages are sufficient to audit the verdict, while an automated score should remain clearly described as a supported share until calibration has been demonstrated.")

head(doc,"CHAPTER 5",1,True); head(doc,"CONCLUSION AND FUTURE SCOPE")
sub(doc,"5.1","Conclusion","TruthLens implements an inspectable evidence-first workflow for reviewing AI-generated text. It extracts candidate statements, retrieves evidence, applies NLI, abstains when evidence is inconclusive, calculates a transparent supported share and stores reports for review. Its evidence and verdict displays help users see why a claim was classified and where the supporting or conflicting passage came from. The project also includes a published research study in which evidence and sampling-consistency features are fused and evaluated on WikiBio. This report distinguishes that experiment from the current application so benchmark performance is not attributed to software that does not yet run the trained fusion model.")
sub(doc,"5.2","Future Scope","Future work should improve both coverage and validation. Priority items are atomic claim decomposition; source-quality ranking and corroboration across independent publishers; more reliable web-page extraction and freshness checks; source upload and document-grounded verification; domain-diverse labelled evaluation with precision, recall, F1, calibration and retrieval metrics; explicit uncertainty calibration; integrating the research fusion model only after reproducing and validating it; user accounts and per-user report history; asynchronous processing and deployment hardening; and citation checking with traceable page-level evidence. Any correction feature should produce evidence-backed revisions and keep the original text visible for audit.")

head(doc,"REFERENCES",1,True)
refs=[
'[1] P. Manakul, A. Liusie, and M. Gales, “SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models,” in Proc. EMNLP, 2023, pp. 9004–9017, doi: 10.18653/v1/2023.emnlp-main.557.',
'[2] S. Farquhar, J. Kossen, L. Kuhn, and Y. Gal, “Detecting hallucinations in large language models using semantic entropy,” Nature, vol. 630, pp. 625–630, 2024, doi: 10.1038/s41586-024-07421-0.',
'[3] L. Kuhn, Y. Gal, and S. Farquhar, “Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation,” in Proc. ICLR, 2023.',
'[4] S. Kadavath et al., “Language Models (Mostly) Know What They Know,” arXiv:2207.05221, 2022.',
'[5] S. Min et al., “FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation,” in Proc. EMNLP, 2023, pp. 12076–12100, doi: 10.18653/v1/2023.emnlp-main.741.',
'[6] J. Thorne, A. Vlachos, C. Christodoulopoulos, and A. Mittal, “FEVER: a Large-scale Dataset for Fact Extraction and VERification,” in Proc. NAACL-HLT, 2018, pp. 809–819, doi: 10.18653/v1/N18-1074.',
'[7] Y. Song, Y. Kim, and M. Iyyer, “VeriScore: Evaluating the factuality of verifiable claims in long-form text generation,” in Findings of EMNLP, 2024, pp. 9447–9474, doi: 10.18653/v1/2024.findings-emnlp.552.',
'[8] J. Wei et al., “Long-form factuality in large language models,” in Advances in Neural Information Processing Systems, vol. 37, 2024, pp. 80756–80827, doi: 10.52202/079017-2567.',
'[9] I. Chern et al., “FacTool: Factuality Detection in Generative AI: A Tool Augmented Framework for Multi-Task and Multi-Domain Scenarios,” arXiv:2307.13528, 2023.',
'[10] L. Tang, P. Laban, and G. Durrett, “MiniCheck: Efficient Fact-Checking of LLMs on Grounding Documents,” in Proc. EMNLP, 2024, pp. 8818–8847, doi: 10.18653/v1/2024.emnlp-main.499.',
'[11] Y. Zha, Y. Yang, R. Li, and Z. Hu, “AlignScore: Evaluating Factual Consistency with A Unified Alignment Function,” in Proc. ACL, 2023, pp. 11328–11348, doi: 10.18653/v1/2023.acl-long.634.',
'[12] L. Gao et al., “RARR: Researching and Revising What Language Models Say, Using Language Models,” in Proc. ACL, 2023, pp. 16477–16508, doi: 10.18653/v1/2023.acl-long.910.',
'[13] S. Dhuliawala et al., “Chain-of-Verification Reduces Hallucination in Large Language Models,” in Findings of ACL, 2024, pp. 3563–3578, doi: 10.18653/v1/2024.findings-acl.212.',
'[14] J. Li, X. Cheng, X. Zhao, J. Nie, and J. Wen, “HaluEval: A Large-Scale Hallucination Evaluation Benchmark for Large Language Models,” in Proc. EMNLP, 2023, pp. 6449–6464, doi: 10.18653/v1/2023.emnlp-main.397.',
'[15] S. Lin, J. Hilton, and O. Evans, “TruthfulQA: Measuring How Models Mimic Human Falsehoods,” in Proc. ACL, 2022, pp. 3214–3252, doi: 10.18653/v1/2022.acl-long.229.',
'[16] D. Bouchard, M. S. Chauhan, D. Skarbrevik, H. Ra, V. Bajaj, and Z. Ahmad, “UQLM: A Python Package for Uncertainty Quantification in Large Language Models,” J. Mach. Learn. Res., vol. 27, no. 13, 2026.',
'[17] R. Lebret, D. Grangier, and M. Auli, “Neural Text Generation from Structured Data with Application to the Biography Domain,” in Proc. EMNLP, 2016, pp. 1203–1213, doi: 10.18653/v1/D16-1128.',
'[18] N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,” in Proc. EMNLP-IJCNLP, 2019, pp. 3982–3992, doi: 10.18653/v1/D19-1410.',
'[19] P. He, J. Gao, and W. Chen, “DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing,” in Proc. ICLR, 2023.',
'[20] M. Laurer, W. van Atteveldt, A. Casas, and K. Welbers, “Less Annotating, More Classifying: Addressing the Data Scarcity Issue of Supervised Machine Learning with Deep Transfer Learning and BERT-NLI,” Political Analysis, vol. 32, no. 1, pp. 84–100, 2024, doi: 10.1017/pan.2023.20.',
'[21] C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, “On Calibration of Modern Neural Networks,” in Proc. ICML, 2017, pp. 1321–1330.',
'[22] L. Huang et al., “A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions,” ACM Trans. Inf. Syst., vol. 43, no. 2, Art. no. 42, 2025, doi: 10.1145/3703155.',
'[23] S. Es, J. James, L. Espinosa Anke, and S. Schockaert, “RAGAs: Automated Evaluation of Retrieval Augmented Generation,” in Proc. EACL System Demonstrations, 2024, pp. 150–158, doi: 10.18653/v1/2024.eacl-demo.16.',
'[24] A. Agarwal, A. K. Rohila, A. Garg, and S. Srivastava, “TruthLens: Fusing Evidence Grounded Verification and Sampling Consistency for Sentence Level Hallucination Detection in Large Language Models,” published project research paper; publication venue and DOI are not listed in the supplied copy.'
]
for ref in refs:
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(.28); p.paragraph_format.first_line_indent=Inches(-.28); p.paragraph_format.space_after=Pt(5); p.paragraph_format.line_spacing=1.08
    font(p.add_run(ref),10.5)

head(doc,"PUBLICATION DETAILS",1,True)
body(doc,"Research paper title: “TruthLens: Fusing Evidence Grounded Verification and Sampling Consistency for Sentence Level Hallucination Detection in Large Language Models.”")
body(doc,"Authors as listed in the supplied paper: Aditya Agarwal, Aditya Kumar Rohila, Ananya Garg, and Somya Srivastava; Department of Computer Science and Engineering, ABES Engineering College, Ghaziabad, India.")
body(doc,"Publication status: Published, as stated by the project team. The supplied copy does not state a venue, publication date, volume/issue, page range or DOI; these bibliographic details should be added from the publisher record before final institutional submission.")
body(doc,"The paper’s central reported result is pooled-retrieval TruthLens fusion AUPRC of 93.07 on NonFact, 48.86 on NonFact*, and 74.45 on Factual. These values belong to the paper’s WikiBio GPT-3 experimental detector. The current application does not yet execute that trained fusion model.")
body(doc,"The complete IEEE paper was supplied separately and is the source for the research-method and benchmark-results discussion in this report.")

head(doc,"APPENDIX A  PROJECT WORKFLOW",1,True)
body(doc,"A user selects General or Research / Academic verification, pastes an AI response and may provide the original question. The Express API validates the text, extracts candidate statements and forwards them to the ML service. The ML service retrieves and ranks passages, computes NLI scores, optionally searches the web for unresolved claims, and returns claim-level verdicts and evidence. The API builds a report and saves it in MongoDB. The interface displays the supported share, verdict counts, original and evidence-filtered responses, individual claims and source passages for manual inspection.")
steps=[
"Enter a response of at least 40 characters and optionally include the question that prompted it.",
"Choose General Verification for general web retrieval or Research / Academic to restrict live search to selected scholarly domains.",
"Review each extracted statement. The baseline permits up to 20 statements per request.",
"Open claim details to inspect the NLI verdict, evidence passage, source title, source URL and retrieval similarity.",
"Treat uncertain claims as unresolved; inspect linked pages independently before relying on a statement.",
"Reopen saved analyses from Reports; current report storage is local MongoDB and is not separated by user accounts."
]
for step in steps:
    p=doc.add_paragraph(style="List Number"); p.paragraph_format.space_after=Pt(5); p.paragraph_format.line_spacing=1.12; font(p.add_run(step),12)
body(doc,"Key scope note: the claim score summarizes evidence verdicts for this input. It is not a guarantee of truth and does not measure the probability that the complete answer is correct.")

doc.core_properties.title=TITLE
doc.core_properties.subject="Third Project Report, B.Tech Computer Science and Engineering, Session 2026-27"
doc.core_properties.author="Aditya Agarwal; Aditya Kumar Rohila; Ananya Garg"
doc.core_properties.keywords="TruthLens, claim verification, hallucination detection, NLI, retrieval"
doc.save(OUT)
print(OUT,"paragraphs",len(doc.paragraphs),"tables",len(doc.tables),"sections",len(doc.sections))
