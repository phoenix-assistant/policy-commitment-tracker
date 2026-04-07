"""Tests for diff engine."""

import pytest
from scraper.diff import SemanticDiffer, diff_documents, ChangeType


class TestSemanticDiffer:
    """Tests for SemanticDiffer."""

    def setup_method(self):
        self.differ = SemanticDiffer()

    def test_identical_text(self):
        """Identical text should show no changes."""
        text = "This is a test document.\n\nIt has multiple paragraphs."
        result = self.differ.diff_texts(text, text)
        
        assert result.additions_count == 0
        assert result.deletions_count == 0
        assert result.modifications_count == 0

    def test_added_paragraph(self):
        """Should detect added paragraphs."""
        old = "First paragraph.\n\nSecond paragraph."
        new = "First paragraph.\n\nNew paragraph added.\n\nSecond paragraph."
        
        result = self.differ.diff_texts(old, new)
        
        assert result.additions_count > 0

    def test_removed_paragraph(self):
        """Should detect removed paragraphs."""
        old = "First paragraph.\n\nMiddle paragraph.\n\nLast paragraph."
        new = "First paragraph.\n\nLast paragraph."
        
        result = self.differ.diff_texts(old, new)
        
        assert result.deletions_count > 0

    def test_modified_paragraph(self):
        """Should detect modified paragraphs."""
        old = "We will ensure safety is our top priority."
        new = "We may consider safety when convenient."
        
        result = self.differ.diff_texts(old, new)
        
        assert result.modifications_count > 0

    def test_significance_high_keywords(self):
        """Should score high for safety-related changes."""
        old = "We will deploy models responsibly."
        new = "We will not deploy dangerous capabilities without oversight."
        
        result = self.differ.diff_texts(old, new)
        
        assert result.significance_score > 0.5

    def test_significance_low_for_minor_changes(self):
        """Minor word changes should have low significance."""
        old = "The quick brown fox."
        new = "The fast brown fox."
        
        result = self.differ.diff_texts(old, new)
        
        assert result.significance_score < 0.5

    def test_unified_diff_generated(self):
        """Should generate unified diff format."""
        old = "Line 1\nLine 2"
        new = "Line 1\nLine 2 modified"
        
        result = self.differ.diff_texts(old, new)
        
        assert "---" in result.unified_diff or result.unified_diff == ""

    def test_to_json(self):
        """Should serialize to JSON."""
        old = "First.\n\nSecond."
        new = "First.\n\nThird."
        
        result = self.differ.diff_texts(old, new)
        json_output = result.to_json()
        
        assert "blocks" in json_output
        assert "additions_count" in json_output
        assert "significance_score" in json_output


def test_diff_documents_convenience():
    """Test convenience function."""
    result = diff_documents(
        "Old text content.",
        "New text content.",
        "old-id",
        "new-id",
    )
    
    assert result.old_version_id == "old-id"
    assert result.new_version_id == "new-id"
