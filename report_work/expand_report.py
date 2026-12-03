from pathlib import Path
from copy import deepcopy
import sys, re, json, hashlib
from collections import Counter
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as A, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.enum.style import WD_STYLE_TYPE

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root/'report_work/packages'))
import pymupdf as pdf

out = Path(sys.argv[1])
out.parent.mkdir(parents=True,exist_ok=True)
d = Document(root/'TruthLens_Final_Project_Report.docx')
ps = d.paragraphs
main = next(p for p in ps if p.text == 'CHAPTER 1')
reference = next(p for p in ps if p.text == 'REFERENCES')
appendix = next(p for p in ps if p.text == 'APPENDIX B  RESEARCH PAPER 1')
def find(text):
    return next(p for p in d.paragraphs if p.text == text)
def run(p,t,size=12,bold=False):
    p.clear()
    r=p.add_run(t)
    r.font.name='Times New Roman'
    r.font.size=Pt(size)
    r.font.color.rgb=RGBColor(0,0,0)
    r.bold=bold
    r.italic=False
    return p
def para(anchor,t,heading=False):
    p=anchor.insert_paragraph_before()
    p.style=d.styles['Heading 3'] if heading else d.styles['Normal']
    p.alignment=A.LEFT if heading else A.JUSTIFY
    p.paragraph_format.keep_together=False
    p.paragraph_format.keep_with_next=heading
    p.paragraph_format.space_before=Pt(8 if heading else 0)
    p.paragraph_format.space_after=Pt(6)
    p.paragraph_format.line_spacing=1.5
    run(p,t,bold=heading)
    return p
def add(anchor, entries):
    for title,text in entries:
        para(anchor,title,True)
        for t in text.split('\n\n'): para(anchor,t)

# Use the reference's academic page rhythm and the college's typography.
for name in ('Heading 1','Heading 2','Heading 3'):
    if name not in d.styles:
        d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    d.styles[name].font.name='Times New Roman'
for p in d.paragraphs:
    if p.style.name.startswith('Heading'):
        if re.match(r'^\d+\.\d+\.\d+',p.text): p.style=d.styles['Heading 3']
        elif re.match(r'^\d+\.\d+',p.text): p.style=d.styles['Heading 2']
        else: p.style=d.styles['Heading 1']
        p.paragraph_format.keep_with_next=True
    if p.text and p._p.xpath('.//w:drawing') == []:
        p.paragraph_format.keep_together=False
        if p.style.name == 'Normal' or p.style.name.startswith('List'):
            p.paragraph_format.line_spacing=1.5
            p.paragraph_format.space_after=Pt(6)
for s in d.sections[:3]:
    s.top_margin=Inches(.94 if s is d.sections[2] else 1)
    s.bottom_margin=Inches(1.0)
    s.footer_distance=Inches(.65)
# Set sections explicitly because python-docx returns new wrapper instances.
d.sections[0].top_margin=Inches(.84)
d.sections[1].top_margin=Inches(.94)
d.sections[2].top_margin=Inches(.94)
for s in d.sections[1:3]:
    s.left_margin=Inches(1.37)
    s.right_margin=Inches(.51)
for p in ps[:20]:
    p.paragraph_format.line_spacing=1.05
    p.paragraph_format.space_after=Pt(11)
    if p.text:
        for r in p.runs:
            r.font.size=Pt(12 if p.text.startswith(('Aditya','Ananya')) else 14)
for r in ps[0].runs:r.font.size=Pt(16)
for p in d.paragraphs:
    if p._p.xpath('.//w:br'):
        # Keep chapter page breaks, but let tables and subsections flow naturally.
        continue
    if re.match(r'^\d+\.\d+',p.text):
        p.paragraph_format.page_break_before=False
        p.paragraph_format.space_before=Pt(10)
        p.paragraph_format.space_after=Pt(6)
    if p.text.startswith(('Table ','Figure ')) and re.match(r'^(Table|Figure) \d+\.\d+:',p.text):
        p.paragraph_format.line_spacing=1.0
        for r in p.runs:r.font.size=Pt(10)
    if p.text == 'Figure 3.2 summarizes the current analysis path from user input to a stored report.':
        p.paragraph_format.page_break_before=False
for t in d.tables[2:]:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing=1.05
                p.paragraph_format.space_after=Pt(3)
                p.paragraph_format.space_before=Pt(3)

# Develop the project-specific reasoning and implementation details.
add(find('1.2 Problem Statement and Motivation'),[
('1.1.1 Factual Claims in Generated Responses',
 'An AI answer can combine definitions, dates, numerical values and general opinions in a single paragraph. A user may recognize the central idea while overlooking an incorrect date or training-data statement. TruthLens therefore represents the answer as a collection of candidate claims, each with its own evidence and verdict. This creates a smaller unit for inspection and preserves useful information when a response contains a mixture of outcomes.\n\nThe BERT example illustrates this problem. A correct expansion of the acronym can appear next to the claim that BERT is unidirectional. The response also includes a broad claim that BERT remains the best NLP model today. These statements require different kinds of evidence and cannot be assessed reliably through one similarity score for the entire paragraph [1], [2].'),
('1.1.2 Evidence and Uncertainty',
 'An evidence-grounded verdict depends on a passage that addresses the factual relationship asserted by a claim. A passage about the southwest monsoon season may be relevant to a sentence about July rainfall, yet omit the information needed to establish that July and August are generally the peak months. Semantic relevance helps retrieve the passage. NLI then assesses whether its actual content supports or contradicts the statement.\n\nSampling-based uncertainty provides another signal by comparing repeated answers to the same question. The paper studies how this signal can complement retrieved evidence. The application exposes optional UQLM output separately so that a user can inspect the consistency signal alongside the source-grounded report [1], [5], [6], [11].')])
add(find('1.3 Objectives'),[
('1.2.1 Retrieval Coverage',
 'A fixed source collection cannot cover every detail a user might submit. The initial application corpus contains only 15 passages. A response may mention the correct topic while adding details absent from those passages. The central retrieval problem is to find evidence at the level of the individual assertion and to preserve uncertainty when the search does not yield a decisive passage.'),
('1.2.2 Traceable Decisions',
 'The user needs to understand both the decision and its basis. TruthLens links each claim to candidate evidence, a source title, source type, URL, relevance value and NLI scores. This allows a reviewer to inspect the source instead of relying solely on a summary percentage. The report history also preserves the original text so a later reviewer can identify exactly what was analyzed.')])
add(find('1.4 Scope'),[
('1.3.1 Functional Objectives',
 'The implemented workflow aims to accept the response and optional question, validate the submission, extract candidate statements, retrieve evidence, produce a verdict for each statement and persist the resulting report. The interface supports selecting a claim, reading its evidence and copying its text or the report. General and Research / Academic modes provide different retrieval scopes.'),
('1.3.2 Research Objectives',
 'The research study investigates whether three evidence features and two sampling-consistency features improve sentence-level hallucination detection when fitted jointly. It evaluates the fused detector against evidence-only and sampling-only baselines using the same grouped folds. The research objectives also include examining sample efficiency, retrieval depth and the contribution of individual features [4].')])
add(find('1.5 Contributions and Report Organization'),[
('1.4.1 Supported Inputs and Use Cases',
 'The current workflow accepts English text between 40 and 12,000 characters, with up to 20 extracted statements. It is suitable for inspecting factual explanations, short research summaries and responses containing identifiable propositions. The optional question provides context for the analysis and can improve a short web search query. The application uses pretrained embedding and inference models.'),
('1.4.2 Present Limitations and Human Review',
 'A long sentence may assert several facts and still produce one candidate claim. Headings and pasted tables can also lose context during extraction. Retrieval can overlook a suitable source, and a relevant source can contain incomplete or outdated information. A user should inspect the cited passage when the consequences of using the claim are important. The interface retains an Uncertain outcome to make unresolved cases visible.\n\nUploaded-source processing, generated factual corrections, user accounts and asynchronous processing are future development items. The current persistence model provides shared local report history. Access control and user-specific records are required before a shared public deployment.')])

add(find('2.2 Evidence Retrieval and NLI'),[
('2.1.1 Atomic Evaluation and Sentence-Level Evaluation',
 'FActScore evaluates the factual precision of long-form generations by decomposing them into atomic facts and checking support against a knowledge source [2]. VeriScore further emphasizes identifying verifiable claims before evaluating them [3]. These approaches motivate fine-grained reporting in TruthLens.\n\nThe present application uses sentence boundaries and simple structural rules for extraction. The paper also evaluates labelled sentences. This choice makes the prototype easier to inspect, while leaving semantic decomposition as an important extension. An evaluation of the extractor should count both missed assertions and cases where one extracted unit combines multiple independent facts.'),
('2.1.2 Sampling Consistency and Semantic Entropy',
 'SelfCheckGPT examines whether a sentence agrees with stochastic responses to the same prompt [1]. Semantic entropy groups answers by meaning so that different wordings of a similar answer do not automatically imply disagreement [5], [6]. Both families require access to multiple generations or associated uncertainty signals.\n\nFor TruthLens, repeated answers are useful because they reveal instability that may remain hidden in one fluent response. The research paper computes NLI relationships between each candidate sentence and its sampled responses, then summarizes those relationships as two numerical features [4].')])
add(find('2.3 Sampling Consistency and Uncertainty'),[
('2.2.1 Dense Retrieval',
 'Sentence embeddings represent text as numerical vectors. Semantically related claims and evidence passages should occupy nearby regions of the embedding space, which makes cosine similarity useful for ranking candidate evidence. Sentence-BERT provides a foundation for efficient sentence representations [22]. TruthLens uses the all-MiniLM-L6-v2 checkpoint to produce normalized vectors for claims and passages.\n\nDense retrieval improves on literal word matching when a source uses a paraphrase. It can still retrieve passages sharing the subject while discussing a different attribute. The application therefore applies a separate NLI comparison after ranking and preserves the retrieved text for inspection.'),
('2.2.2 Natural Language Inference',
 'NLI treats the evidence as a premise and the claim as a hypothesis. Entailment indicates that the premise supports the hypothesis, contradiction indicates a conflict, and neutral indicates that the hypothesis cannot be resolved from that premise. FEVER demonstrates the importance of coupling evidence retrieval with claim verification [7]. DeBERTa-based inference models provide the pretrained classifier used by this project [8], [9].\n\nThe decision depends on the passage supplied to the model. An accurate claim can receive a neutral relationship when the passage omits the necessary detail. TruthLens evaluates several retrieved passages and applies explicit relevance, confidence and conflict rules before choosing a report verdict.')])
add(find('2.4 Research Gap'),[
('2.3.1 UQLM Integration',
 'UQLM supplies a modular interface for uncertainty quantification in language-model applications [11]. TruthLens contains an optional LongTextQA adapter that requires an original question, the optional Python dependencies and a configured model account. When available, its output is stored as a separate report field. The core evidence workflow can complete when the adapter is unconfigured or fails.'),
('2.3.2 Grounding and Calibration',
 'MiniCheck and AlignScore illustrate document-grounded checking, where the quality of the supplied context matters directly [12], [13]. Calibration addresses a different issue, namely how well numerical confidence corresponds to observed correctness across examples [14]. These distinctions guide the project’s reporting design. Retrieval relevance, NLI confidence, supported share and sampling consistency each describe a different part of the process.')])
add(find('CHAPTER 3'),[
('2.4.1 Synthesis for TruthLens',
 'The literature motivates three design choices. First, verify smaller factual units and retain their source context. Second, expose an unresolved verdict when the available evidence is insufficient. Third, evaluate combined evidence and sampling signals under the same experimental splits. The prototype implements the first two choices and the paper evaluates the third on WikiBio [4].\n\nFuture evaluation must examine how these choices behave outside a biography benchmark. Open-web results introduce changing content, duplicated reports and inconsistent source quality. Their effect should be measured at retrieval and verdict stages so that improvements can be attributed to the component that produced them.')])

add(find('3.2 Claim Extraction'),[
('3.1.1 Interface and Service Responsibilities',
 'The React interface collects the input and presents analysis progress, validation errors and the completed report. Express validates the request, extracts claims, invokes the verification service and saves the result. FastAPI owns model loading, embedding retrieval, NLI comparison and optional live search. MongoDB stores the assembled report document.\n\nThis division makes it possible to change retrieval or inference without coupling the browser to the search provider or model runtime. TypeScript report interfaces describe the data returned to the frontend. The Python service exchanges claim IDs and text with the API so the final verdicts can be matched to the extracted statements.'),
('3.1.2 Input Validation',
 'The API trims the response and accepts a length from 40 to 12,000 characters. The optional question is limited to 2,000 characters. Invalid text returns HTTP 400. Uploaded Sources currently returns HTTP 422, as does an input containing more than 20 extracted claims or no checkable statements. These checks occur before model inference.\n\nThe frontend disables submission for empty input and displays progress during analysis. The API validates again because a caller can submit a request independently of the interface. Model errors and database failures return a service-unavailable response so the user can retry after the dependency is restored.')])
add(find('3.3 Evidence Retrieval'),[
('3.2.1 Sentence Segmentation and Source Positions',
 'The extractor iterates over non-empty lines and uses Intl.Segmenter with sentence granularity. It further divides each sentence on semicolons, removes leading list markers and rejects very short fragments. Each retained claim receives an ID plus its start and end positions in the original response. These positions support traceability between the extracted unit and the submitted text.\n\nA numbered heading may be skipped by the structural rules. This is a practical baseline whose limitations should be evaluated against manually annotated inputs. Removing list markers can also remove meaningful leading numerical material in difficult formats, so extraction quality requires its own review.'),
('3.2.2 Pasted Table Rows',
 'Tab-separated input with at least three columns receives special handling. The extractor interprets the columns as a subject, a period and conditions. A seasonal-weather row can yield one statement about the months and another about the described conditions. Common table labels are skipped.\n\nThis rule reflects the weather tables encountered during development. It is specialized handling for that row pattern. Arbitrary tables with different semantics require a more general extraction strategy, together with tests covering headings, units and incomplete rows.')])
add(find('3.4 NLI Verdict and Abstention'),[
('3.3.1 Curated Evidence and Similarity',
 'Each source record includes an ID, title, passage, URL and source type. Some weather records also contain a topic label. The collection contains source excerpts and concise summaries linked to research papers, Google BERT documentation, FEVER and IMD material. Academic mode filters the local collection to research-paper records.\n\nFor a claim vector c and evidence vector e, cosine similarity is computed as (c · e) / (||c|| × ||e||). The vectors are normalized during embedding, so their dot product supplies the similarity used for ranking. The service retains up to three local candidates above 0.28. A separate relevance gate of 0.34 applies when deciding a verdict.'),
('3.3.2 LangSearch Retrieval',
 'Only locally unresolved claims trigger optional web search. A query uses the claim text and may append a short original question for context. The adapter requests up to five pages per query and text of up to 3,000 characters per page. It validates the response structure, requires an HTTP or HTTPS URL, removes duplicate URLs and discards very short text.\n\nResearch / Academic mode restricts searches to configured scholarly hosts, including arXiv, ACL Anthology, PubMed, Nature, Science and IEEE Xplore. General mode supports broader retrieval. The adapter infers a source-type label from the host, which helps the interface identify the candidate’s origin. This host classification requires independent source-quality assessment for stronger verification.'),
('3.3.3 Chunking and Execution',
 'Returned page text is split into chunks of approximately 850 characters. Each chunk retains its original URL and title. The verifier ranks those chunks and keeps up to four web candidates with distinct URLs, then recomputes the verdict using local and web evidence together.\n\nThe service overlaps at most four search requests using a thread pool. Embedding and NLI inference remain serial within the request to avoid competing CPU inference work. Search failures are counted in the retrieval summary and leave the available local evidence intact.')])
add(find('3.5 Scoring, Reporting and Storage'),[
('3.4.1 Decision Thresholds',
 'For every eligible passage, the model produces entailment, contradiction and neutral probabilities. A support or contradiction candidate needs relevance of at least 0.34, a label probability of at least 0.70 and a margin of at least 0.20 over the competing labels. The service multiplies the selected label probability by retrieval relevance to rank decisive candidates.\n\nThe strongest candidate supplies the initial verdict. If an opposite decisive candidate has weighted strength within 0.08 of it, the result becomes Uncertain. If no candidate passes the gates, the result is also Uncertain. The stored confidence is the winning label probability for a decisive verdict.'),
('3.4.2 Explanation and Evidence Presentation',
 'The returned explanation identifies whether an indexed passage or a web page supports or conflicts with the claim. A weather-specific explanation can refer to IMD’s national seasonal classification and the possibility of regional differences. Unresolved claims receive an explanation that the source passages did not provide decisive evidence.\n\nThe winning passage is moved to the front of the evidence list. A reviewer can then inspect the other candidates and any competing relationships. Confidence bars and retrieval values remain attached to the relevant claim or passage, while the report summary aggregates claim outcomes.')])
add(find('3.6 Research Experiment'),[
('3.5.1 Supported Share and Evidence Coverage',
 'Let N be the number of extracted claims, Ns the supported count and Nc the contradicted count. Supported share is round(100 × Ns / N). Evidence coverage is 100 × (Ns + Nc) / N. These two values answer different review questions. A report can have broad evidence coverage and a low supported share when several claims are contradicted.\n\nFor the six-claim demonstration, Ns = 4, Nc = 1 and N = 6. Supported share is 67%, and five of six claims have decisive verdicts. The unresolved claim remains in the denominator. When every claim is unresolved, the interface leaves the supported share unavailable.'),
('3.5.2 Report Persistence and Retrieval',
 'MongoDB stores an analysis ID and a report object with timestamps. The report contains the original input, selected mode, claim positions and verdicts, evidence passages, retrieval summary, embedding and NLI identifiers, optional UQLM status and the filtered response. The ID has a unique index so reports can be reopened consistently.\n\nPOST /api/analyses creates a completed report. GET /api/analyses returns paginated summaries containing the question or preview, timestamp, counts and supported share. GET /api/analyses/:id retrieves the full report. The history endpoint accepts bounded pagination parameters, and previously saved reports have their presentation score recalculated using the current scoring rule.'),
('3.5.3 Filtered Response Construction',
 'The report builder retains supported statements, prefixes uncertain statements with [Unverified] and omits contradicted statements. It joins the retained text into an evidence-filtered response. The original response remains in the report to support comparison.\n\nThe current process preserves retained wording rather than generating replacement facts. A future correction model would need to produce revisions tied to evidence and preserve an audit trail linking each edit to the original statement.')])
add(find('3.7 Privacy and Failure Handling'),[
('3.6.1 Evidence and Sampling Feature Definitions',
 'The paper uses three evidence features. Evidence lack of entailment is one minus the highest entailment probability among retrieved chunks. Strongest contradiction is the maximum contradiction probability. Retrieval gap is one minus the highest cosine similarity. Each feature increases when the evidence gives a stronger reason to question the sentence [4].\n\nFor each sampled response, the sampling contradiction score divides contradiction probability by the sum of entailment and contradiction probabilities, then averages across responses. Sampling lack of entailment is one minus the mean entailment probability. The five-feature vector therefore summarizes retrieval, source relationships and disagreement across repeated generations.'),
('3.6.2 Fusion and Grouped Evaluation',
 'Feature standardization uses only training-fold statistics. A logistic regression then maps the standardized vector to a hallucination probability using the sigmoid of its weighted sum plus an intercept. The paper specifies L2 regularization with C = 1. The fitted weights remain inspectable because each coefficient corresponds to one named feature [4].\n\nFive folds are grouped by passage, with seed 42. This keeps the sentences from one biography together and gives every sentence an out-of-fold prediction. All compared feature subsets use the same folds. The paper reports 1,000 passage-level bootstrap resamples to assess metric uncertainty and paired differences.'),
('3.6.3 Metrics and Interpretation',
 'AUPRC measures how precision varies as recall changes while the detection threshold moves. The paper reports average precision on a 0–100 scale for NonFact, NonFact* and Factual. AUROC summarizes discrimination over false-positive and true-positive rates. F1 combines precision and recall at the selected threshold. Expected calibration error compares confidence and observed correctness across confidence bins [4], [14].\n\nThe positive class changes between the three tasks. NonFact includes minor and major inaccuracies. NonFact* focuses on major inaccuracies after excluding 32 fully hallucinated passages. Factual treats accurate sentences as positive. A score must therefore be interpreted with its task definition and evaluation split.')])
add(find('CHAPTER 4'),[
('3.7.1 Service Failures and Retrieval Status',
 'The API waits up to five minutes for the verification service and uses a shorter timeout for optional UQLM scoring. The LangSearch adapter applies a 12-second timeout to each search request. A failed search can yield partial retrieval without stopping the report, while a model or persistence failure prevents report creation and returns HTTP 503.\n\nHealth endpoints provide dependency information for diagnosis. The Express health response reports database connection state and ML availability. FastAPI reports source count, model-load state and whether web search is configured. These operational indicators help distinguish a service connection problem from an unresolved factual claim.'),
('3.7.2 Credentials and Data Handling',
 'The search key is loaded on the Python server from environment configuration or the project .env file. The browser receives the report data, which excludes the provider credential. When live search is enabled, unresolved claim text and sometimes the original question are transmitted to the search provider. Deployment planning should account for the sensitivity of submitted text.\n\nThe current system stores reports without user-account isolation. A shared deployment requires authentication, authorization, retention controls and redacted operational logs. These are deployment requirements to implement and validate before offering private histories to multiple users.')])

add(find('4.2 Research Findings'),[
('4.1.1 Dataset Composition and Retrieval Conditions',
 'The WikiBio GPT-3 benchmark contains 238 generated passages and 1,908 annotated sentences. Accurate sentences account for 27.0%, minor inaccuracies for 33.1% and major inaccuracies for 39.9%. Each prompt also supplies twenty sampled responses. The evidence pool comprises 2,576 chunks derived from the reference biographies [4].\n\nOracle retrieval tests the detector with the subject’s reference article already selected. Pooled retrieval adds the challenge of finding evidence among all biographies. This comparison exposes how retrieval errors affect both the evidence branch and the fused detector.'),
('4.1.2 Baseline Comparability',
 'The matched SelfCheck NLI baseline and the two-feature uncertainty branch share the experiment’s grouped folds and inference checkpoint. The final comparator row reproduces a published SelfCheckGPT NLI result obtained with a different checkpoint [1], [4]. Within-experiment comparisons therefore provide the clearest account of the effect of adding evidence features.\n\nThe application’s live example uses its own base NLI checkpoint and threshold rules. Its supported share describes the six submitted claims. Research AUPRC describes ranking performance over labelled benchmark sentences.')])
add(find('4.3 Implemented Application'),[
('4.2.1 Retrieval Robustness',
 'Moving from oracle to pooled retrieval changes fusion NonFact AUPRC from 94.19 to 93.07, a decrease of 1.12 points. The evidence branch changes from 90.39 to 84.03, a decrease of 6.36 points. In the reported experiment, the sampling features help maintain detection performance when retrieval must search a larger pool [4].\n\nThe paper reports that pooled retrieval returns a chunk from the correct article first for 60.27% of sentences, within the top five for 74.06% and within the top ten for 79.30%. These figures measure retrieval of the correct article and should be read alongside the downstream NLI results.'),
('4.2.2 Feature Ablations and Sample Efficiency',
 'The pooled sampling contradiction feature has weight 0.823, while strongest source contradiction has weight 0.211. Removing the sampling contradiction feature gives 90.01 NonFact AUPRC, the largest decrease among the listed removals. Removing source contradiction yields 93.10, close to the full model’s 93.07 [4].\n\nThe five-sample fusion result suggests an opportunity to reduce generation cost on this benchmark. Its transfer to other topics, models and retrieval conditions needs evaluation. In particular, open-web evidence can introduce source duplication and time variation that are absent from the closed biography pool.')])
add(find('4.4 Limits and Evaluation Needs'),[
('4.3.2 Interpretation of the Demonstration',
 'The supported acronym expansion is matched to source text that defines BERT directly. The unidirectional-model assertion receives a contradictory verdict. The broad ranking statement remains unresolved, and its lack of a specific task or comparison date makes it difficult to evaluate precisely. These outcomes illustrate why one response benefits from several independent claim verdicts.\n\nThe filtered response removes the contradicted statement and labels the unresolved ranking claim. A reviewer can still reopen the original response and inspect the individual evidence records. The final 67% value is consistent with the four supported claims out of six.'),
('4.3.3 Retrieval Failure Case',
 'The second saved run returned one supported, one contradicted and four uncertain claims after all four web queries failed. Its supported share fell to 17%. The input was unchanged, so the comparison shows the effect of missing live evidence on that run’s coverage.\n\nThe report explicitly records failed searches and keeps unresolved claims uncertain. This behavior is important when an external provider times out or returns unusable content. It allows users to distinguish a lack of decisive evidence from a source that actually conflicts with a statement.')])
add(find('CHAPTER 5'),[
('4.4.1 Evaluation Coverage',
 'The available live results establish that the input, extraction, retrieval, report display and persistence stages can complete together for the recorded example. They also show the report’s response to failed web retrieval. A single example cannot establish performance across factual topics, writing styles or claim complexity.\n\nThe next evaluation should use independently labelled claim-evidence pairs. Reviewers should label support, contradiction and insufficient evidence, record the source passages and adjudicate disagreements. Topic or document splits can reduce overlap between development and held-out cases.'),
('4.4.2 Proposed Measurements',
 'Extraction evaluation should measure how many annotated factual assertions are recovered and how often unrelated propositions are merged. Retrieval evaluation should measure whether relevant evidence appears among the top candidates. Verdict evaluation should report class-wise precision, recall and macro F1. A confusion matrix would show which outcomes are most often confused.\n\nOperational evaluation should record model initialization time, later-request latency, search calls, failed searches and the size of saved reports. The report should identify whether each timing includes downloads or cold startup. These measurements remain planned until a controlled evaluation has been performed.'),
('4.4.3 Difficult Claims and Source Quality',
 'Numerical quantities, comparative statements and time-sensitive facts need careful source alignment. A news article describing one unusually wet July does not automatically establish a general seasonal pattern. A training-data claim may require the original model paper, while an opinion about the best model needs a defined benchmark and comparison date.\n\nSource-type badges and domain filters provide context but do not establish independent corroboration. Future work should identify copied stories, rank primary sources and preserve retrieval timestamps. Conflicting credible evidence should remain available to the reviewer even when the aggregate result is unresolved.')])
add(find('5.2 Future Scope'),[
('5.1.1 Project Contributions',
 'The project delivers a working verification interface, a service boundary for retrieval and inference, source-grounded claim reports and persistent analysis history. The published research manuscript contributes an experiment combining five interpretable features on a sentence-labelled benchmark. Together, these elements provide a basis for studying both the verification workflow and the effect of evidence on hallucination detection.'),
('5.1.2 Lessons from Development',
 'The development examples demonstrate that factual coverage depends on both source availability and the wording of the extracted claim. Adding live search broadens the evidence pool, while introducing network failures and varying source quality. Reliable presentation therefore requires explicit uncertainty, accessible passages and a score whose calculation can be inspected.')])
add(find('REFERENCES'),[
('5.2.1 Retrieval and Verification Improvements',
 'Priority improvements are atomic claim decomposition, stronger source-quality ranking and corroboration across independent sources. A document-ingestion path could support uploaded research papers or controlled institutional collections. Each change should be evaluated with fixed labelled cases so its effect on retrieval and verdict quality can be measured.'),
('5.2.2 Application and Research Integration',
 'Future application work includes user-specific access, asynchronous analyses and clear processing status for longer inputs. The research fusion model requires reproduction, versioned weights and evaluation on the application’s retrieval setting before deployment. A correction component should produce evidence-supported edits and retain the original response for audit.')])
for p in d.paragraphs:
    if p.text.startswith('Numerical quantities, comparative statements and time-sensitive facts'):
        run(p,'Numerical, comparative and time-sensitive claims require precise evidence. One unusually wet July cannot establish a general seasonal pattern. Training-data claims may require the original model paper, while model rankings need a named benchmark and comparison date.')
    elif p.text.startswith('Source-type badges and domain filters provide context'):
        run(p,'Future work should rank primary sources, detect copied material, retain retrieval dates and preserve conflicting evidence for review. Domain filters and source badges provide context that reviewers can use when judging evidence quality.')

# Update the publication record from the newly supplied acceptance communication.
publication=find('PUBLICATION DETAILS')
for p in d.paragraphs:
    if p.text.startswith('Publication status reported by the project team'):
        run(p,'Status: Accepted for WcAISR-2027. Final publication remains subject to the conference and IEEE requirements stated in the acceptance communication.')
    elif p.text.startswith('Presentation venue and selected mode'):
        run(p,'Conference: World Conference on Autonomous Intelligent Systems & Robotics (WcAISR-2027). Scheduled dates: 21–22 January 2027. Venue: Chandigarh University, Mohali, India. Selected presentation mode: Online.')
    elif p.text.startswith('Publication record:'):
        run(p,'Paper ID: 701. IEEE conference record number: 72076. The supplied acceptance communication confirms acceptance and requests final manuscript, compliance and copyright formalities. The message states that qualifying papers will be submitted for consideration for IEEE Xplore, with final inclusion subject to IEEE evaluation and approval.')
        para(find('APPENDIX A  PROJECT WORKFLOW'),'The supplied notice does not include its receipt date, so the calendar date corresponding to its two-day submission deadline cannot be established from this copy. The DOI, final proceedings record, plagiarism report and presentation certificate remain pending. Appendix C records the relevant acceptance details.')
    elif p.text.startswith('[4] '):
        run(p,p.text.replace('project research manuscript reproduced in Appendix B.','accepted WcAISR-2027 research paper, Paper ID 701, manuscript reproduced in Appendix B.'))
    elif p.text.startswith('The published research paper [4]'):
        run(p,p.text.replace('The published research paper [4]','The accepted research paper [4]'))
    elif p.text.startswith('The project also includes a published'):
        run(p,p.text.replace('published','conference-accepted'))
for p in d.paragraphs:
    if 'published research study' in p.text:run(p,p.text.replace('published research study','conference-accepted research study'))
    if 'published research manuscript' in p.text:run(p,p.text.replace('published research manuscript','accepted research manuscript'))
    if p.text == '4.1 Published Benchmark Results':
        run(p,'4.1 Research Benchmark Results',bold=True)
    if p.text.startswith('Research paper title:'):
        for r in p.runs:r.font.bold=False

# Add acceptance-record evidence without executing the notice's submission instructions.
s=d.add_section()
s.left_margin=Inches(1.37);s.right_margin=Inches(.51)
s.top_margin=Inches(.94);s.bottom_margin=Inches(1)
pg=s._sectPr.find(qn('w:pgNumType'))
if pg is not None:pg.attrib.pop(qn('w:start'),None)
ap=d.add_paragraph(style='Heading 1')
run(ap,'APPENDIX C  ACCEPTANCE COMMUNICATION',14,True)
ap.alignment=A.CENTER
for text in [
    'This appendix records the acceptance details from the conference communication supplied by the project team. The original message should be retained with the project submission records.',
    'Addressee: Aditya Agarwal.',
    'Paper ID: 701.',
    'Paper title: TruthLens: Fusing Evidence Grounded Verification and Sampling Consistency for Sentence Level Hallucination Detection in Large Language Models.',
    'Conference: World Conference on Autonomous Intelligent Systems & Robotics (WcAISR-2027).',
    'Scheduled dates and venue: 21–22 January 2027, Chandigarh University, Mohali, India.',
    'Acceptance: The organizing committee congratulates the author on acceptance of the paper.',
    'Publication conditions: The notice requests an IEEE PDF eXpress-compliant final PDF, matching editable manuscript and completed copyright formalities through CMT. It also specifies compliance with plagiarism and research-integrity requirements.',
    'IEEE consideration: Accepted, registered and presented papers satisfying the stated requirements will be submitted for consideration for IEEE Xplore. The notice states that final publication remains subject to IEEE evaluation and approval.',
    'Date evidence: The supplied copy contains no message timestamp. Its relative deadline cannot be converted to a calendar date from the available text.',
]:
    p=d.add_paragraph();run(p,text);p.paragraph_format.space_after=Pt(8);p.paragraph_format.line_spacing=1.5

# Move lengthy figure/table material with its introduction and use the reference's caption style.
for p in d.paragraphs:
    if re.fullmatch(r'(?:Figure|Table) \d+\.\d+: .+',p.text) and '\t' not in p.text:
        p.alignment=A.CENTER
        p.paragraph_format.line_spacing=1
        for r in p.runs:r.font.size=Pt(10);r.bold=False;r.italic=False
    if p.style.name in ('Heading 1','Heading 2','Heading 3'):
        p.paragraph_format.keep_with_next=True
        for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(14 if p.style.name=='Heading 1' else 12);r.bold=True;r.font.color.rgb=RGBColor(0,0,0)
    if p.text.startswith('[') and re.match(r'^\[\d+\]',p.text):
        p.paragraph_format.line_spacing=1.15
        p.paragraph_format.space_after=Pt(7)
    if p.text == 'Worked example of verdict aggregation':
        run(p,'3.7.3 Worked Example of Verdict Aggregation',bold=True)
        p.style=d.styles['Heading 3']
for p in d.paragraphs:
    if p.text == '3.7.3 Worked Example of Verdict Aggregation':
        # Place the worked example before the new failure-handling subsections.
        block=[p,p._p.getnext(),p._p.getnext().getnext()]
        target=find('3.7.1 Service Failures and Retrieval Status')
        for v in block:
            target._p.addprevious(v._p if hasattr(v,'_p') else v)
        run(p,'3.7.1 Worked Example of Verdict Aggregation',bold=True)
        run(target,'3.7.2 Service Failures and Retrieval Status',bold=True)
        run(find('3.7.2 Credentials and Data Handling'),'3.7.3 Credentials and Data Handling',bold=True)
        break

# Native heading page breaks keep added content in the correct chapter.
for p in list(d.paragraphs):
    for br in p._p.xpath('.//w:br[@w:type="page"]'):
        br.getparent().remove(br)
    if p.text.startswith('CHAPTER ') or p.text in ('DECLARATION','CERTIFICATE','ACKNOWLEDGEMENT','ABSTRACT','TABLE OF CONTENTS','REFERENCES','PUBLICATION DETAILS','APPENDIX A  PROJECT WORKFLOW'):
        p.paragraph_format.page_break_before=True
    if not p.text and not p._p.xpath('.//w:drawing|.//w:pict|.//w:object|.//w:sectPr'):
        p._p.getparent().remove(p._p)
for t in d.tables[2:]:
    for i,row in enumerate(t.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next=i<len(t.rows)-1
                p.paragraph_format.keep_together=True
for p in d.paragraphs:
    if p.text.startswith('Table ') and not re.match(r'^Table \d+\.\d+:',p.text):
        p.paragraph_format.keep_with_next=True
    following=p._p.getnext()
    if following is not None and following.tag==qn('w:p'):
        from docx.text.paragraph import Paragraph
        next_text=Paragraph(following,d).text
        if re.match(r'^Table \d+\.\d+:',next_text):
            p.paragraph_format.keep_with_next=True

# Keep IEEE reference numbers in order of their first use after the expansion.
from docx.text.paragraph import Paragraph
from docx.table import Table
refs=[]
past_references=False
for p in d.paragraphs:
    if p.text=='REFERENCES':
        past_references=True
    elif p.text=='PUBLICATION DETAILS':
        break
    elif past_references and re.match(r'^\[\d+\] ',p.text):
        refs.append(p)
records={int(re.match(r'^\[(\d+)\]',p.text)[1]):p.text.split('] ',1)[1] for p in refs}
order={}
pattern=re.compile(r'\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?')
def cite_text(text):
    def replace(match):
        low=int(match[1]); high=int(match[2]) if match[2] else low
        numbers=[]
        for old in range(low,high+1):
            if old in records:
                numbers.append(order.setdefault(old,len(order)+1))
        return ', '.join(f'[{n}]' for n in sorted(numbers)) if numbers else match[0]
    return pattern.sub(replace,text)
for element in d.element.body:
    if element is reference._p:break
    items=[]
    if element.tag==qn('w:p'):
        items=[Paragraph(element,d)]
    elif element.tag==qn('w:tbl'):
        items=[p for row in Table(element,d).rows for cell in row.cells for p in cell.paragraphs]
    for p in items:
        if pattern.search(p.text):
            size=p.runs[0].font.size if p.runs else None
            bold=bool(p.runs[0].bold) if p.runs else False
            run(p,cite_text(p.text),size.pt if size else 12,bold)
for old in records:order.setdefault(old,len(order)+1)
for p,(old,new) in zip(refs,order.items()):
    run(p,f'[{new}] {records[old]}')

# Rebuild the contents and lists with dotted leaders and actual nested subsection titles.
contents=find('TABLE OF CONTENTS')
next_list=find('LIST OF TABLES')
element=contents._p.getnext()
while element is not next_list._p:
    following=element.getnext()
    element.getparent().remove(element)
    element=following
for p in (next_list,find('LIST OF FIGURES'),find('LIST OF SYMBOLS'),find('LIST OF ABBREVIATIONS')):
    p.paragraph_format.page_break_before=True
run(contents,'TABLE OF CONTENTS',14,True)
toc=[]
prelim=['DECLARATION','CERTIFICATE','ACKNOWLEDGEMENT','ABSTRACT','LIST OF TABLES','LIST OF FIGURES','LIST OF SYMBOLS','LIST OF ABBREVIATIONS']
toc.extend((t,0,t) for t in prelim)
body_paragraphs=d.paragraphs
in_main=False
for idx,p in enumerate(body_paragraphs):
    if p._p == main._p:in_main=True
    if not in_main:continue
    if re.fullmatch(r'CHAPTER \d',p.text):
        title=body_paragraphs[idx+1].text
        toc.append((p.text+' – '+title,0,p.text+' '+title))
    elif re.match(r'^\d+\.\d+ ',p.text):
        toc.append((p.text,1,p.text))
    elif re.match(r'^\d+\.\d+\.\d+ ',p.text):
        toc.append((p.text,2,p.text))
    elif p.text in ('REFERENCES','PUBLICATION DETAILS') or p.text.startswith('APPENDIX '):
        toc.append((p.text,0,p.text))

mapping={}
if len(sys.argv)>2:
    rendered=pdf.open(sys.argv[2])
    def flat(v):return re.sub(r'\s+',' ',v).strip().casefold()
    pages=[flat(x.get_text()) for x in rendered]
    main_start=next(i for i,t in enumerate(pages) if re.search(r'chapter 1 introduction',t) and '1.1 problem background' in t and i>8)
    # Match physical headings by their separate text lines so body mentions cannot shadow them.
    def locate(label,start=main_start):
        q=flat(label)
        for i in range(start,len(pages)):
            text=pages[i]
            if q in text:
                words=rendered[i].get_text().splitlines()
                nums=[x.strip() for x in words if re.fullmatch(r'\s*(?:\d+|[ivxl]+)\s*',x)]
                return i,nums[0]
        raise ValueError('Missing index target '+label)
    for label in prelim:
        for i in range(1,main_start):
            text=rendered[i].get_text().splitlines()
            nonempty=[x.strip() for x in text if x.strip()]
            if label in nonempty and len(nonempty)<50:
                nums=[x for x in nonempty if re.fullmatch(r'[ivxl]+',x)]
                if nums:mapping[label]=nums[0]
    chapter_positions={}
    for title,level,key in toc:
        if key in prelim:continue
        i,n=locate(key)
        mapping[key]=n
        if key.startswith('CHAPTER '):chapter_positions[key]=(i,int(n))
    chapters=list(chapter_positions)
    for idx,key in enumerate(chapters):
        _,n=chapter_positions[key]
        end=(chapter_positions[chapters[idx+1]][1]-1) if idx+1<len(chapters) else int(locate('REFERENCES')[1])-1
        mapping[key]=f'{n}–{end}' if end>n else str(n)
    for p in d.paragraphs:
        if '\t' not in p.text and re.fullmatch(r'(?:Figure|Table) \d+\.\d+: .+',p.text.strip()):
            _,n=locate(p.text)
            mapping[p.text]=n

def leader(anchor,label,key,level=0,bold=False):
    p=anchor.insert_paragraph_before()
    p.alignment=A.LEFT
    p.paragraph_format.left_indent=Inches(.13*level)
    p.paragraph_format.first_line_indent=Inches(0)
    p.paragraph_format.space_after=Pt(4)
    p.paragraph_format.line_spacing=1
    p.paragraph_format.keep_together=True
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.35-.13*level),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    run(p,label+'\t'+mapping.get(key,'00'),size=11,bold=bold)
    return p
for idx,(title,level,key) in enumerate(toc):
    p=leader(next_list,title,key,level,bold=title.startswith('CHAPTER') or title in ('REFERENCES','PUBLICATION DETAILS'))
    if idx%30==0 and idx:
        p.paragraph_format.page_break_before=True

for label,endlabel,prefix in [('LIST OF TABLES','LIST OF FIGURES','Table'),('LIST OF FIGURES','LIST OF SYMBOLS','Figure')]:
    start=find(label);end=find(endlabel)
    element=start._p.getnext()
    while element is not end._p:
        following=element.getnext();element.getparent().remove(element);element=following
    captions=[p.text for p in d.paragraphs if re.fullmatch(prefix+r' \d+\.\d+: .+',p.text.strip()) and '\t' not in p.text]
    for caption in captions:
        leader(end,caption,caption)

# Strip accidental manual blank pages preceding explicit page-break headings.
for p in list(d.paragraphs):
    if not p.text and p._p.xpath('.//w:br') and not p._p.xpath('.//w:sectPr'):
        following=p._p.getnext()
        if following is not None and following.tag==qn('w:p'):
            props=following.find(qn('w:pPr'))
            if props is not None and props.find(qn('w:pageBreakBefore')) is not None:
                p._p.getparent().remove(p._p)

# Leave the supplied manuscript reproduction at its original proportions.
d.core_properties.title=ps[0].text
d.core_properties.subject='Expanded TruthLens project report in the supplied reference format'
d.save(out)
print('Saved',out,'contents entries',len(toc),'paragraphs',len(d.paragraphs))
