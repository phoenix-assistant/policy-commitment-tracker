"""Semantic diff engine for document comparison."""

import difflib
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ChangeType(str, Enum):
    """Types of changes."""

    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    UNCHANGED = "unchanged"


@dataclass
class DiffBlock:
    """A block of changes in a diff."""

    change_type: ChangeType
    old_text: str | None = None
    new_text: str | None = None
    old_line_start: int | None = None
    old_line_end: int | None = None
    new_line_start: int | None = None
    new_line_end: int | None = None
    similarity: float = 0.0  # For modifications, how similar are old/new


@dataclass
class DiffResult:
    """Result of document comparison."""

    old_version_id: str | None = None
    new_version_id: str | None = None
    blocks: list[DiffBlock] = field(default_factory=list)
    additions_count: int = 0
    deletions_count: int = 0
    modifications_count: int = 0
    unified_diff: str = ""
    significance_score: float = 0.0

    def to_json(self) -> dict[str, Any]:
        """Convert to JSON-serializable dict."""
        return {
            "old_version_id": self.old_version_id,
            "new_version_id": self.new_version_id,
            "blocks": [
                {
                    "change_type": b.change_type.value,
                    "old_text": b.old_text,
                    "new_text": b.new_text,
                    "old_line_start": b.old_line_start,
                    "old_line_end": b.old_line_end,
                    "new_line_start": b.new_line_start,
                    "new_line_end": b.new_line_end,
                    "similarity": b.similarity,
                }
                for b in self.blocks
            ],
            "additions_count": self.additions_count,
            "deletions_count": self.deletions_count,
            "modifications_count": self.modifications_count,
            "significance_score": self.significance_score,
        }


class SemanticDiffer:
    """Semantic diff engine that understands document structure."""

    # Keywords that indicate significant policy changes
    SIGNIFICANT_KEYWORDS = {
        "high": [
            "will not",
            "will never",
            "commit",
            "promise",
            "guarantee",
            "ensure",
            "must",
            "shall",
            "require",
            "prohibit",
            "forbidden",
            "safety",
            "harm",
            "dangerous",
            "catastrophic",
            "existential",
            "agi",
            "superintelligence",
            "deployment",
            "release",
            "capability",
            "threshold",
        ],
        "medium": [
            "may",
            "might",
            "could",
            "should",
            "recommend",
            "suggest",
            "consider",
            "evaluate",
            "assess",
            "review",
            "policy",
            "guideline",
            "principle",
        ],
    }

    def __init__(self):
        self.sequence_matcher = difflib.SequenceMatcher()

    def normalize_text(self, text: str) -> str:
        """Normalize text for comparison."""
        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)
        # Normalize quotes
        text = text.replace(""", '"').replace(""", '"').replace("'", "'").replace("'", "'")
        return text.strip()

    def split_into_paragraphs(self, text: str) -> list[str]:
        """Split text into meaningful paragraphs."""
        paragraphs = re.split(r"\n\s*\n|\n{2,}", text)
        return [p.strip() for p in paragraphs if p.strip()]

    def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute similarity ratio between two texts."""
        self.sequence_matcher.set_seqs(text1.lower(), text2.lower())
        return self.sequence_matcher.ratio()

    def compute_significance(self, old_text: str | None, new_text: str | None) -> float:
        """Compute significance score for a change (0-1)."""
        text = (old_text or "") + " " + (new_text or "")
        text_lower = text.lower()

        score = 0.0

        for keyword in self.SIGNIFICANT_KEYWORDS["high"]:
            if keyword in text_lower:
                score += 0.15

        for keyword in self.SIGNIFICANT_KEYWORDS["medium"]:
            if keyword in text_lower:
                score += 0.05

        change_length = len(old_text or "") + len(new_text or "")
        if change_length > 500:
            score += 0.2
        elif change_length > 200:
            score += 0.1
        elif change_length > 50:
            score += 0.05

        return min(1.0, score)

    def diff_texts(
        self,
        old_text: str,
        new_text: str,
        old_version_id: str | None = None,
        new_version_id: str | None = None,
    ) -> DiffResult:
        """Compute semantic diff between two text versions."""
        result = DiffResult(
            old_version_id=old_version_id,
            new_version_id=new_version_id,
        )

        old_paragraphs = self.split_into_paragraphs(self.normalize_text(old_text))
        new_paragraphs = self.split_into_paragraphs(self.normalize_text(new_text))

        matcher = difflib.SequenceMatcher(None, old_paragraphs, new_paragraphs)

        max_significance = 0.0

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for idx in range(i1, i2):
                    result.blocks.append(
                        DiffBlock(
                            change_type=ChangeType.UNCHANGED,
                            old_text=old_paragraphs[idx],
                            new_text=new_paragraphs[j1 + (idx - i1)],
                            old_line_start=idx + 1,
                            new_line_start=j1 + (idx - i1) + 1,
                        )
                    )

            elif tag == "replace":
                old_chunk = "\n\n".join(old_paragraphs[i1:i2])
                new_chunk = "\n\n".join(new_paragraphs[j1:j2])
                similarity = self.compute_similarity(old_chunk, new_chunk)
                significance = self.compute_significance(old_chunk, new_chunk)
                max_significance = max(max_significance, significance)

                result.blocks.append(
                    DiffBlock(
                        change_type=ChangeType.MODIFIED,
                        old_text=old_chunk,
                        new_text=new_chunk,
                        old_line_start=i1 + 1,
                        old_line_end=i2,
                        new_line_start=j1 + 1,
                        new_line_end=j2,
                        similarity=similarity,
                    )
                )
                result.modifications_count += 1

            elif tag == "delete":
                removed_text = "\n\n".join(old_paragraphs[i1:i2])
                significance = self.compute_significance(removed_text, None)
                max_significance = max(max_significance, significance)

                result.blocks.append(
                    DiffBlock(
                        change_type=ChangeType.REMOVED,
                        old_text=removed_text,
                        old_line_start=i1 + 1,
                        old_line_end=i2,
                    )
                )
                result.deletions_count += i2 - i1

            elif tag == "insert":
                added_text = "\n\n".join(new_paragraphs[j1:j2])
                significance = self.compute_significance(None, added_text)
                max_significance = max(max_significance, significance)

                result.blocks.append(
                    DiffBlock(
                        change_type=ChangeType.ADDED,
                        new_text=added_text,
                        new_line_start=j1 + 1,
                        new_line_end=j2,
                    )
                )
                result.additions_count += j2 - j1

        # Generate unified diff
        old_lines = old_text.split("\n")
        new_lines = new_text.split("\n")
        result.unified_diff = "\n".join(
            difflib.unified_diff(
                old_lines,
                new_lines,
                fromfile="old",
                tofile="new",
                lineterm="",
            )
        )

        result.significance_score = max_significance
        return result


def diff_documents(
    old_text: str,
    new_text: str,
    old_version_id: str | None = None,
    new_version_id: str | None = None,
) -> DiffResult:
    """Convenience function to diff two documents."""
    differ = SemanticDiffer()
    return differ.diff_texts(old_text, new_text, old_version_id, new_version_id)
