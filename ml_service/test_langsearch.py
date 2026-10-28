import io
import json
import unittest
from unittest.mock import patch

from ml_service.langsearch import LangSearchClient, SearchError, WebPage, passages


class LangSearchTests(unittest.TestCase):
    def test_requires_server_key(self):
        self.assertEqual(LangSearchClient(api_key="").search("Test claim"), [])

    def test_parses_source_text_and_retains_url(self):
        body = {"code": 200, "data": {"webPages": {"value": [
            {"name": "IMD guidance", "url": "https://mausam.imd.gov.in/monsoon", "text": "The southwest monsoon season runs from June through September in India. " * 2},
            {"name": "No text", "url": "https://example.org/empty", "snippet": "Only a snippet"},
            {"name": "Invalid URL", "url": "javascript:alert(1)", "text": "A" * 100},
        ]}}}
        with patch("ml_service.langsearch.urlopen", return_value=io.BytesIO(json.dumps(body).encode())) as opened:
            pages = LangSearchClient(api_key="test-key").search("India monsoon season")
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0].url, "https://mausam.imd.gov.in/monsoon")
        self.assertEqual(pages[0].source_type, "official-documentation")
        request = opened.call_args.args[0]
        self.assertEqual(json.loads(request.data)["contents"]["text"]["max_characters"], 3000)
        self.assertEqual(passages(pages[0])[0]["origin"], "langsearch")

    def test_academic_mode_restricts_domains(self):
        body = {"code": "200", "data": {"webPages": {"value": [
            {"name": "Paper", "url": "https://arxiv.org/abs/1234", "text": "A research abstract with enough text to serve as a candidate source passage. " * 2},
            {"name": "Blog", "url": "https://example.com/post", "text": "A blog post with enough text to serve as a candidate source passage. " * 2},
        ]}}}
        with patch("ml_service.langsearch.urlopen", return_value=io.BytesIO(json.dumps(body).encode())) as opened:
            pages = LangSearchClient(api_key="test-key").search("Research claim", academic=True)
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0].source_type, "research-paper")
        self.assertIn("arxiv.org", json.loads(opened.call_args.args[0].data)["includeDomains"])

    def test_bad_response_does_not_create_evidence(self):
        with patch("ml_service.langsearch.urlopen", return_value=io.BytesIO(b'{"code":429}')):
            with self.assertRaises(SearchError):
                LangSearchClient(api_key="test-key").search("A claim")

    def test_page_text_is_chunked(self):
        page = WebPage("Title", "https://example.org", "word " * 500, "web-page")
        chunks = passages(page)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk["passage"]) <= 850 for chunk in chunks))


if __name__ == "__main__":
    unittest.main()
