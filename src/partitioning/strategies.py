"""Partition strategy definitions and selection logic.

Wraps the Unstructured PartitionStrategy constants and provides
guidance on choosing an appropriate strategy for different use cases.
"""

from __future__ import annotations

import logging
from enum import Enum

from unstructured.partition.utils.constants import PartitionStrategy

logger = logging.getLogger(__name__)


class PartitioningStrategy(str, Enum):
    """Available partitioning strategies with descriptions.

    Each strategy trades off between speed and accuracy:
        AUTO     - Per-format decision (recommended default).
        FAST     - Text extraction only; fastest but no layout analysis.
        HI_RES   - Deep learning layout detection; most accurate.
        OCR_ONLY - Full OCR on every page; for scanned documents.
    """

    AUTO = PartitionStrategy.AUTO
    FAST = PartitionStrategy.FAST
    HI_RES = PartitionStrategy.HI_RES
    OCR_ONLY = PartitionStrategy.OCR_ONLY

    @property
    def description(self) -> str:
        """Return a human-readable description of this strategy."""
        descriptions = {
            self.AUTO: (
                "Automatically selects the best strategy per document type. "
                "Uses FAST for text-based formats and HI_RES for PDFs with tables."
            ),
            self.FAST: (
                "Direct text extraction without deep learning models. "
                "Best for high throughput when layout precision is not critical."
            ),
            self.HI_RES: (
                "Layout detection with deep learning models for precise element "
                "classification, table extraction, and coordinate data."
            ),
            self.OCR_ONLY: (
                "Full OCR on every page. "
                "Best for scanned documents or images without embedded text."
            ),
        }
        return descriptions[self]

    @classmethod
    def from_string(cls, value: str) -> PartitioningStrategy:
        """Create a strategy from a string value.

        Args:
            value: Strategy name (case-insensitive).

        Returns:
            The corresponding PartitioningStrategy.

        Raises:
            ValueError: If the string does not match any strategy.
        """
        try:
            return cls(value.lower())
        except ValueError:
            valid = ", ".join(s.value for s in cls)
            raise ValueError(
                f"Unknown strategy '{value}'. Valid strategies: {valid}"
            ) from None


def select_strategy(strategy_name: str) -> str:
    """Validate and return a partition strategy string.

    Args:
        strategy_name: Name of the strategy (auto, fast, hi_res, ocr_only).

    Returns:
        The validated strategy string suitable for the partition() API.
    """
    strategy = PartitioningStrategy.from_string(strategy_name)
    logger.info("Selected partitioning strategy: %s - %s", strategy.value, strategy.description)
    return strategy.value
