"""Element processing, serialization, and filtering.

Provides utilities for working with partitioned Element objects:
serializing to JSON/dict/CSV, filtering by type, and applying
text cleaning functions.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Callable, Iterable, Optional, Type

from unstructured.documents.elements import Element, Text
from unstructured.staging.base import (
    elements_from_dicts,
    elements_from_json,
    elements_to_dicts,
    elements_to_json,
)

logger = logging.getLogger(__name__)


class ElementProcessor:
    """Process, filter, and serialize partitioned elements.

    Provides methods for converting elements to various output formats,
    filtering by element type, and applying text transformations.

    Args:
        indent: JSON indentation level. Defaults to 4.
        encoding: Output file encoding. Defaults to "utf-8".

    Example:
        >>> processor = ElementProcessor()
        >>> json_str = processor.to_json(elements)
        >>> processor.save_json(elements, "output/results.json")
    """

    def __init__(
        self,
        indent: int = 4,
        encoding: str = "utf-8",
    ) -> None:
        self.indent = indent
        self.encoding = encoding

    def to_json(self, elements: Iterable[Element]) -> str:
        """Serialize elements to a JSON string.

        Args:
            elements: Iterable of Element objects to serialize.

        Returns:
            JSON string representation of the elements.
        """
        elements_list = list(elements)
        logger.info("Serializing %d elements to JSON", len(elements_list))
        return elements_to_json(elements_list, indent=self.indent)

    def to_dicts(self, elements: Iterable[Element]) -> list[dict[str, Any]]:
        """Convert elements to a list of dictionaries.

        Args:
            elements: Iterable of Element objects.

        Returns:
            List of element dictionaries.
        """
        return elements_to_dicts(elements)

    def save_json(
        self,
        elements: Iterable[Element],
        output_path: str,
    ) -> str:
        """Serialize elements to JSON and write to a file.

        Args:
            elements: Iterable of Element objects.
            output_path: Path to the output JSON file.

        Returns:
            The JSON string that was written.
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        elements_list = list(elements)
        logger.info(
            "Saving %d elements to %s",
            len(elements_list),
            output_path,
        )

        return elements_to_json(
            elements_list,
            filename=str(path),
            indent=self.indent,
            encoding=self.encoding,
        )

    def save_csv(
        self,
        elements: Iterable[Element],
        output_path: str,
    ) -> None:
        """Save elements as a CSV file.

        Writes element type, text, and key metadata fields.

        Args:
            elements: Iterable of Element objects.
            output_path: Path to the output CSV file.
        """
        import csv

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        elements_list = list(elements)
        logger.info("Saving %d elements to CSV: %s", len(elements_list), output_path)

        with open(path, "w", newline="", encoding=self.encoding) as f:
            writer = csv.writer(f)
            writer.writerow([
                "element_id", "type", "text", "page_number", "filename",
            ])
            for el in elements_list:
                writer.writerow([
                    el.id,
                    type(el).__name__,
                    el.text if hasattr(el, "text") else "",
                    getattr(el.metadata, "page_number", ""),
                    getattr(el.metadata, "filename", ""),
                ])

    @staticmethod
    def filter_by_type(
        elements: Iterable[Element],
        element_types: list[Type[Element]],
    ) -> list[Element]:
        """Filter elements to only include specified types.

        Args:
            elements: Iterable of Element objects.
            element_types: List of Element subclasses to keep.

        Returns:
            Filtered list of elements matching the specified types.

        Example:
            >>> from unstructured.documents.elements import Title, NarrativeText
            >>> titles = ElementProcessor.filter_by_type(elements, [Title])
        """
        type_tuple = tuple(element_types)
        return [el for el in elements if isinstance(el, type_tuple)]

    @staticmethod
    def apply_cleaners(
        elements: list[Element],
        cleaners: list[Callable[[str], str]],
    ) -> list[Element]:
        """Apply text cleaning functions to all text-based elements.

        Uses the Element.apply() method to run each cleaner on elements
        that have text content (subclasses of Text).

        Args:
            elements: List of Element objects.
            cleaners: List of string transformation functions.

        Returns:
            The same list of elements with cleaners applied in-place.
        """
        text_elements = [el for el in elements if isinstance(el, Text)]
        for el in text_elements:
            el.apply(*cleaners)
        logger.info(
            "Applied %d cleaners to %d text elements",
            len(cleaners),
            len(text_elements),
        )
        return elements

    @staticmethod
    def load_from_json(file_path: str) -> list[Element]:
        """Load elements from a JSON file.

        Args:
            file_path: Path to a JSON file containing serialized elements.

        Returns:
            List of deserialized Element objects.
        """
        logger.info("Loading elements from %s", file_path)
        return elements_from_json(filename=file_path)

    @staticmethod
    def get_element_summary(elements: Iterable[Element]) -> dict[str, int]:
        """Get a count of elements grouped by type.

        Args:
            elements: Iterable of Element objects.

        Returns:
            Dictionary mapping element type names to their counts.
        """
        counts: dict[str, int] = {}
        for el in elements:
            type_name = type(el).__name__
            counts[type_name] = counts.get(type_name, 0) + 1
        return dict(sorted(counts.items()))
