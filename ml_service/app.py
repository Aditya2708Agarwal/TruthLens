"""Evidence retrieval and NLI for the first TruthLens verification slice."""

from __future__ import annotations

import json
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path
from typing import Literal

import torch
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from ml_service.langsearch import LangSearchClient, SearchError, passages


# Load project-local secrets before reading model settings or handling requests.
# Existing process environment variables take precedence over .env values.
load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)
EMBEDDING_MODEL = os.getenv("TRUTHLENS_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
NLI_MODEL = os.getenv("TRUTHLENS_NLI_MODEL", "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli")
SOURCES = json.loads((Path(__file__).parent / "sources.json").read_text(encoding="utf-8"))
app = FastAPI(title="TruthLens verification service", version="0.1.0")


class CandidateClaim(BaseModel):
    id: str
    text: str = Field(min_length=5, max_length=1000)


class VerificationRequest(BaseModel):
    claims: list[CandidateClaim] = Field(min_length=1, max_length=20)
    mode: Literal["general", "academic"] = "general"
    question: str | None = Field(default=None, max_length=2000)


class UncertaintyRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    response: str = Field(min_length=40, max_length=12000)


@lru_cache(maxsize=1)
def models():
    embedder = SentenceTransformer(EMBEDDING_MODEL, device="cpu")
    tokenizer = AutoTokenizer.from_pretrained(NLI_MODEL)
    classifier = AutoModelForSequenceClassification.from_pretrained(NLI_MODEL)
    classifier.eval()
    return embedder, tokenizer, classifier


def nli_scores(passage: str, claim: str, tokenizer, classifier) -> dict[str, float]:
    inputs = tokenizer(passage, claim, return_tensors="pt", truncation=True, max_length=512)
    with torch.inference_mode():
        probabilities = torch.softmax(classifier(**inputs).logits[0], dim=-1).tolist()
    labels = {str(classifier.config.id2label[i]).lower(): float(value) for i, value in enumerate(probabilities)}
    return {
        "entailment": labels.get("entailment", 0.0),
        "contradiction": labels.get("contradiction", 0.0),
        "neutral": labels.get("neutral", 0.0),
    }


def decide_verdict(evidence: list[dict]) -> tuple[str, float | None, dict | None]:
    """Abstain unless a relevant passage has one dominant NLI relationship."""
    decisive = []
    for item in evidence:
        if item["relevance"] < 0.34:
            continue
        scores = item["nli"]
        for verdict, label in (("supported", "entailment"), ("contradicted", "contradiction")):
            strength = scores[label]
            other = max(value for key, value in scores.items() if key != label)
            if strength >= 0.70 and strength - other >= 0.20:
                decisive.append((strength * item["relevance"], verdict, strength, item))
    if not decisive:
        return "uncertain", None, None
    decisive.sort(key=lambda item: item[0], reverse=True)
    _, verdict, confidence, best = decisive[0]
    if any(candidate[1] != verdict and candidate[0] >= decisive[0][0] - 0.08 for candidate in decisive[1:]):
        return "uncertain", None, None
    return verdict, round(confidence, 4), best


def explanation_for(verdict: str, best: dict | None) -> str:
    location = "web page" if best and best.get("origin") == "langsearch" else "indexed passage"
    if verdict == "supported" and best:
        return f"The {location} from {best['title']} supports this claim. Review the linked source for context."
    if verdict == "contradicted" and best:
        topic = best.get("topic")
        if isinstance(topic, str) and topic.startswith("weather-"):
            return f"This differs from the IMD national seasonal classification in {best['title']}. Regional or informal season boundaries may differ."
        return f"The {location} from {best['title']} conflicts with this claim. Review the linked source for context."
    return "The available source passages do not provide decisive evidence for this claim. It should be checked before use."


def weather_topic(claim: str) -> str | None:
    """Keep season-specific evidence from deciding a different season's claim."""
    lower = claim.lower()
    if not re.search(r"\bindia\b|\bindian\b", lower):
        return None
    if "southwest monsoon" in lower:
        return "weather-southwest"
    if "post-monsoon" in lower or "northeast monsoon" in lower:
        return "weather-post"
    if "winter" in lower:
        return "weather-winter"
    if "summer" in lower or "pre-monsoon" in lower or "hot weather" in lower:
        return "weather-summer"
    if "weather season" in lower or "monsoon" in lower:
        return "weather-overview"
    return None


@app.get("/health")
def health():
    return {"status": "ok", "sourceCount": len(SOURCES), "modelsLoaded": models.cache_info().currsize > 0,
            "webSearchConfigured": LangSearchClient().configured}


@app.post("/uncertainty")
async def uncertainty(payload: UncertaintyRequest):
    """Optional UQLM signal; consistency is separate from evidence verification."""
    if not os.getenv("OPENAI_API_KEY"):
        return {"status": "not_configured", "score": None}
    try:
        from langchain_openai import ChatOpenAI
        from uqlm import LongTextQA

        llm = ChatOpenAI(model=os.getenv("TRUTHLENS_UQLM_MODEL", "gpt-4o-mini"))
        scorer = LongTextQA(llm=llm, scorers=["exact_match"], response_refinement=False)
        result = await scorer.score(
            prompts=[payload.question], responses=[payload.response],
            num_questions=2, num_claim_qa_responses=3, show_progress_bars=False,
        )
        rows = result.to_df()
        score = float(rows.iloc[0]["exact_match"])
        return {"status": "completed", "score": round(score, 4)}
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"UQLM unavailable: {type(error).__name__}") from error


def _rank_evidence(claim: str, sources: list[dict], embedder, tokenizer, classifier,
                   *, limit: int = 3, topic: str | None = None, vectors=None,
                   unique_urls: bool = False) -> list[dict]:
    if not sources:
        return []
    if vectors is None:
        vectors = embedder.encode([item["passage"] for item in sources], normalize_embeddings=True)
    claim_vector = embedder.encode(claim, normalize_embeddings=True)
    eligible = (
        (index, float(similarity)) for index, similarity in enumerate(vectors @ claim_vector)
        if topic is None or sources[index].get("topic") in {topic, "weather-overview"}
    )
    evidence = []
    seen_urls: set[str] = set()
    for index, relevance in sorted(eligible, key=lambda pair: pair[1], reverse=True):
        if len(evidence) >= limit:
            break
        if relevance < 0.28:
            break
        source = sources[index]
        if unique_urls and source["url"] in seen_urls:
            continue
        seen_urls.add(source["url"])
        evidence.append({
            "id": source["id"], "title": source["title"], "passage": source["passage"],
            "sourceType": source["sourceType"], "url": source["url"],
            "origin": source.get("origin", "curated"), "topic": source.get("topic"),
            "relevance": round(max(0.0, min(1.0, relevance)), 4),
            "nli": nli_scores(source["passage"], claim, tokenizer, classifier),
        })
    return evidence


def _claim_result(claim: CandidateClaim, evidence: list[dict]) -> dict:
    verdict, confidence, best = decide_verdict(evidence)
    if best:
        evidence.sort(key=lambda item: item["id"] != best["id"])
    return {"id": claim.id, "text": claim.text, "verdict": verdict,
            "confidence": confidence, "explanation": explanation_for(verdict, best), "evidence": evidence}


@app.post("/verify")
def verify(payload: VerificationRequest):
    try:
        embedder, tokenizer, classifier = models()
        allowed = [item for item in SOURCES if payload.mode != "academic" or item["sourceType"] == "research-paper"]
        local_vectors = embedder.encode([item["passage"] for item in allowed], normalize_embeddings=True) if allowed else None
        results = []
        unresolved = []
        for claim in payload.claims:
            local = _rank_evidence(claim.text, allowed, embedder, tokenizer, classifier,
                                   topic=weather_topic(claim.text), vectors=local_vectors)
            result = _claim_result(claim, local)
            results.append(result)
            if result["verdict"] == "uncertain":
                unresolved.append((claim, result))

        search = LangSearchClient()
        searched = 0
        failures = 0
        web_pages = 0
        if search.configured and unresolved:
            # Network calls overlap; model inference stays serial to avoid CPU contention.
            with ThreadPoolExecutor(max_workers=4) as pool:
                futures = {pool.submit(search.search, claim.text, question=payload.question,
                                       academic=payload.mode == "academic"): (claim, result)
                           for claim, result in unresolved}
                for future in as_completed(futures):
                    claim, result = futures[future]
                    searched += 1
                    try:
                        pages = future.result()
                    except SearchError:
                        failures += 1
                        continue
                    web_pages += len(pages)
                    chunks = [chunk for page in pages for chunk in passages(page)]
                    web_evidence = _rank_evidence(claim.text, chunks, embedder, tokenizer, classifier,
                                                  limit=4, unique_urls=True)
                    updated = _claim_result(claim, result["evidence"] + web_evidence)
                    result.update(updated)
        status = ("not_configured" if not search.configured else
                  "not_needed" if not unresolved else
                  "failed" if failures == searched else
                  "partial" if failures else "completed")
        return {"claims": results, "corpusSize": len(allowed),
                "retrieval": {"provider": "langsearch", "status": status,
                              "searchedClaims": searched, "failedSearches": failures, "webPages": web_pages},
                "models": {"embedding": EMBEDDING_MODEL, "nli": NLI_MODEL}}
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"Verification models unavailable: {type(error).__name__}") from error
