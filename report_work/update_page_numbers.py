import re
from pathlib import Path
import fitz
from docx import Document

root=Path(r"C:\Users\LENOVO\OneDrive\Desktop\major")
docx_path=root/"TruthLens_Project_Report.docx"
pdf_path=root/"report_work"/"TruthLens_Project_Report.pdf"
pdf=fitz.open(pdf_path)
pages=[re.sub(r"\s+"," ",p.get_text()).strip().lower() for p in pdf]
def shown(n):
    if n>=12: return str(n-11)
    val=n
    roman=""
    for amount,mark in ((10,"x"),(9,"ix"),(5,"v"),(4,"iv"),(1,"i")):
        while val>=amount: roman+=mark; val-=amount
    return roman
def find_page(key,start=12):
    q=re.sub(r"\s+"," ",key).strip().lower()
    for i in range(start-1,len(pages)):
        if q in pages[i]: return shown(i+1)
    raise ValueError("Cannot locate report content: "+key)
front={
 "DECLARATION":"ii","CERTIFICATE":"iii","ACKNOWLEDGEMENT":"iv","ABSTRACT":"v",
 "LIST OF TABLES":"viii","LIST OF FIGURES":"ix","LIST OF SYMBOLS":"x","LIST OF ABBREVIATIONS":"xi"
}
doc=Document(docx_path)
toc={}
for label in [
 "CHAPTER 1  INTRODUCTION","1.1 Problem Background","1.2 Problem Statement and Motivation","1.3 Objectives","1.4 Scope","1.5 Contributions and Report Organization",
 "CHAPTER 2  LITERATURE REVIEW","2.1 Hallucination and Claim-Level Evaluation","2.2 Evidence Retrieval and NLI","2.3 Sampling Consistency and Uncertainty","2.4 Research Gap",
 "CHAPTER 3  METHODOLOGY","3.1 System Requirements and Design","3.2 Claim Extraction","3.3 Evidence Retrieval","3.4 NLI Verdict and Abstention","3.5 Scoring, Reporting and Storage","3.6 Research Experiment","3.7 Privacy and Failure Handling",
 "CHAPTER 4  RESULT AND DISCUSSION","4.1 Published Benchmark Results","4.2 Research Findings","4.3 Implemented Application","4.4 Limits and Evaluation Needs",
 "CHAPTER 5  CONCLUSION AND FUTURE SCOPE","5.1 Conclusion","5.2 Future Scope","REFERENCES","PUBLICATION DETAILS","APPENDIX A  PROJECT WORKFLOW"]:
    query=label.replace("  "," ")
    toc[label]=find_page(query)
toc.update(front)
for table in doc.tables[:2]:
    for row in table.rows:
        label=row.cells[0].text.strip()
        if label in toc: row.cells[1].text=toc[label]
tables={"Table 2.1: Summary of selected related work","Table 3.1: Current application components","Table 3.2: Evidence verdict rules","Table 4.1: WikiBio GPT-3 benchmark composition","Table 4.2: Reported AUPRC results from the research paper","Table 4.3: Pooled-setting feature ablation results"}
figures={"Figure 3.1: TruthLens application architecture","Figure 3.2: Claim verification workflow"}
for p in doc.paragraphs:
    text=p.text
    if "__PAGE__" not in text: continue
    label=next((x for x in tables|figures if x in text),None)
    if label: p.text=f"{label}     {find_page(label)}"
doc.save(docx_path)
print("Page numbers updated; ToC entries:",len(toc),"tables and figures:",len(tables|figures))
