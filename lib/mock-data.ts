import type { VerificationReport } from "./types";

export const exampleQuestion = "What are BERT and the Transformer, and how was BERT pretrained?";
export const exampleResponse = "BERT stands for Bidirectional Encoder Representations from Transformers. The Transformer is based solely on attention mechanisms. The BERT pre-training corpus did not include English Wikipedia. BERT remains the best NLP model today.";

export const mockReport: VerificationReport = {
  id: "report-001",
  question: exampleQuestion,
  response: exampleResponse,
  reliabilityScore: 50,
  createdAt: "2026-08-17T10:24:00Z",
  mode: "general",
  assessment: "2 supported and 1 contradicted claim; 1 remains uncertain.",
  scoreMethod: "2 of 4 claims are supported by available evidence (50% supported). 1 claim remains unresolved; unresolved does not mean contradicted.",
  sourceScope: "Illustrative report using the BERT and Transformer source collection.",
  verifiedResponse: "BERT stands for Bidirectional Encoder Representations from Transformers. The Transformer is based solely on attention mechanisms. [Unverified] BERT remains the best NLP model today.",
  claims: [
    {
      id: "claim-1", text: "BERT stands for Bidirectional Encoder Representations from Transformers.", verdict: "supported", confidence: 0.987,
      explanation: "The BERT paper explicitly expands the model name.",
      evidence: [{ id: "bert-paper-intro", title: "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding", passage: "We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers.", sourceType: "research-paper", relevance: 0.89, url: "https://arxiv.org/abs/1810.04805" }],
    },
    {
      id: "claim-2", text: "The Transformer is based solely on attention mechanisms.", verdict: "supported", confidence: 0.987,
      explanation: "The original Transformer paper describes an architecture based solely on attention.",
      evidence: [{ id: "transformer-paper", title: "Attention Is All You Need", passage: "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.", sourceType: "research-paper", relevance: 0.87, url: "https://arxiv.org/abs/1706.03762" }],
    },
    {
      id: "claim-3", text: "The BERT pre-training corpus did not include English Wikipedia.", verdict: "contradicted", confidence: 0.999,
      explanation: "The BERT paper explicitly lists English Wikipedia in its pre-training corpus.",
      evidence: [{ id: "bert-paper-data", title: "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding", passage: "For the pre-training corpus we use the BooksCorpus (800M words) and English Wikipedia (2,500M words).", sourceType: "research-paper", relevance: 0.84, url: "https://arxiv.org/pdf/1810.04805" }],
    },
    {
      id: "claim-4", text: "BERT remains the best NLP model today.", verdict: "uncertain", confidence: null,
      explanation: "The indexed sources do not establish a current, task-independent ranking of NLP models.",
      evidence: [],
    },
  ],
};

export const recentReports = [
  { id: "report-001", title: "BERT and Transformer overview (demo)", score: 50, claims: 4, time: "Illustrative" },
];
