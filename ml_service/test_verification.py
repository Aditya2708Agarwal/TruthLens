import unittest
from unittest.mock import patch

import numpy as np

from ml_service.app import CandidateClaim, VerificationRequest, decide_verdict, explanation_for, verify, weather_topic
from ml_service.langsearch import SearchError, WebPage


def evidence(entailment, contradiction, neutral, relevance=0.8):
    return {"id": "test", "title": "Test source", "relevance": relevance,
            "nli": {"entailment": entailment, "contradiction": contradiction, "neutral": neutral}}


class VerdictTests(unittest.TestCase):
    def test_abstains_without_evidence(self):
        self.assertEqual(decide_verdict([])[0], "uncertain")

    def test_supports_with_strong_relevant_entailment(self):
        self.assertEqual(decide_verdict([evidence(.91, .03, .06)])[0], "supported")

    def test_contradicts_with_strong_relevant_conflict(self):
        self.assertEqual(decide_verdict([evidence(.02, .94, .04)])[0], "contradicted")

    def test_abstains_when_passage_is_not_relevant(self):
        self.assertEqual(decide_verdict([evidence(.95, .02, .03, .1)])[0], "uncertain")

    def test_weather_claims_use_season_specific_evidence(self):
        self.assertEqual(weather_topic("In India, the summer season occurs from March to May."), "weather-summer")
        self.assertEqual(weather_topic("The southwest monsoon in India brings rain."), "weather-southwest")

    def test_non_weather_contradiction_explains_evidence_without_topic(self):
        best = {"title": "BERT paper", "topic": None, "origin": "curated"}
        self.assertIn("conflicts with this claim", explanation_for("contradicted", best))

    def test_unresolved_claim_uses_live_evidence(self):
        class Embedder:
            def encode(self, text, normalize_embeddings=True):
                def vector(value):
                    return [0.0, 1.0] if "unrelated local" in value else [1.0, 0.0]
                return np.array([vector(item) for item in text] if isinstance(text, list) else vector(text))

        class Search:
            configured = True

            def search(self, claim, **kwargs):
                return [WebPage("Weather service", "https://mausam.imd.gov.in/monsoon",
                                "The southwest monsoon season in India runs from June to September. " * 3,
                                "official-documentation")]

        local = [{"id": "local", "title": "Unrelated", "passage": "unrelated local source text",
                  "sourceType": "reference", "url": "https://example.org"}]
        with patch("ml_service.app.models", return_value=(Embedder(), None, None)), \
             patch("ml_service.app.SOURCES", local), \
             patch("ml_service.app.LangSearchClient", return_value=Search()), \
             patch("ml_service.app.nli_scores", return_value={"entailment": .95, "contradiction": .02, "neutral": .03}):
            result = verify(VerificationRequest(claims=[CandidateClaim(id="claim-1", text="The southwest monsoon season in India runs from June to September.")]))
        self.assertEqual(result["claims"][0]["verdict"], "supported")
        self.assertEqual(result["claims"][0]["evidence"][0]["origin"], "langsearch")
        self.assertEqual(result["retrieval"]["webPages"], 1)

    def test_failed_search_keeps_claim_uncertain(self):
        class Embedder:
            def encode(self, text, normalize_embeddings=True):
                return np.array([[0.0, 1.0]] if isinstance(text, list) else [1.0, 0.0])

        class Search:
            configured = True

            def search(self, claim, **kwargs):
                raise SearchError("Unavailable")

        local = [{"id": "local", "title": "Unrelated", "passage": "unrelated local source text",
                  "sourceType": "reference", "url": "https://example.org"}]
        with patch("ml_service.app.models", return_value=(Embedder(), None, None)), \
             patch("ml_service.app.SOURCES", local), \
             patch("ml_service.app.LangSearchClient", return_value=Search()):
            result = verify(VerificationRequest(claims=[CandidateClaim(id="claim-1", text="The southwest monsoon season in India runs from June to September.")]))
        self.assertEqual(result["claims"][0]["verdict"], "uncertain")
        self.assertEqual(result["retrieval"]["status"], "failed")


if __name__ == "__main__":
    unittest.main()
