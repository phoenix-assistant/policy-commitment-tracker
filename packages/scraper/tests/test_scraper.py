"""Tests for document scraper."""

import pytest
from scraper.scraper import DocumentScraper


class TestDocumentScraper:
    """Tests for DocumentScraper."""

    def test_compute_hash_deterministic(self):
        """Hash should be deterministic."""
        scraper = DocumentScraper()
        text = "Test content"
        
        hash1 = scraper.compute_hash(text)
        hash2 = scraper.compute_hash(text)
        
        assert hash1 == hash2

    def test_compute_hash_different_for_different_text(self):
        """Different text should produce different hashes."""
        scraper = DocumentScraper()
        
        hash1 = scraper.compute_hash("Text A")
        hash2 = scraper.compute_hash("Text B")
        
        assert hash1 != hash2

    def test_extract_text_removes_scripts(self):
        """Should remove script tags from HTML."""
        scraper = DocumentScraper()
        html = """
        <html>
        <body>
            <script>alert('bad');</script>
            <p>Good content</p>
        </body>
        </html>
        """
        
        text = scraper.extract_text(html, "http://example.com")
        
        assert "alert" not in text
        assert "Good content" in text

    def test_extract_text_removes_styles(self):
        """Should remove style tags from HTML."""
        scraper = DocumentScraper()
        html = """
        <html>
        <body>
            <style>.hidden { display: none; }</style>
            <p>Visible content</p>
        </body>
        </html>
        """
        
        text = scraper.extract_text(html, "http://example.com")
        
        assert "display: none" not in text
        assert "Visible content" in text

    def test_extract_text_preserves_paragraphs(self):
        """Should preserve paragraph structure."""
        scraper = DocumentScraper()
        html = """
        <html>
        <body>
            <p>First paragraph</p>
            <p>Second paragraph</p>
        </body>
        </html>
        """
        
        text = scraper.extract_text(html, "http://example.com")
        
        assert "First paragraph" in text
        assert "Second paragraph" in text
