"""Document partitioning using the Unstructured partition API.

Provides a high-level interface for partitioning documents into
structured elements with configurable strategies and options.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import IO, Any, Optional

from unstructured.documents.elements import Element
from unstructured.partition.auto import partition

from src.partitioning.strategies import PartitioningStrategy, select_strategy

logger = logging.getLogger(__name__)


class DocumentPartitioner:
    """Partition documents into structured elements.

    Wraps the Unstructured ``partition()`` function with a clean interface
    and validated configuration.

    Args:
        strategy: Partitioning strategy name. Defaults to "auto".
        languages: Languages present in the document (ISO 639-1 codes).
        detect_language_per_element: Detect language per element vs. document level.
        hi_res_model_name: Layout detection model for hi_res strategy.
        starting_page_number: Page number for the first page.
        skip_infer_table_types: Document types to skip table extraction for.
        extract_images_in_pdf: Extract images from PDFs (hi_res only).
        extract_image_block_types: Element types to extract images for.
        extract_image_block_output_dir: Directory to save extracted images.
        extract_image_block_to_payload: Store images as base64 in metadata.

    Example:
        >>> partitioner = DocumentPartitioner(strategy="fast")
        >>> elements = partitioner.partition("report.pdf")
        >>> for el in elements:
        ...     print(f"{type(el).__name__}: {el.text[:80]}")
    """

    def __init__(
        self,
        strategy: str = "auto",
        languages: Optional[list[str]] = None,
        detect_language_per_element: bool = False,
        hi_res_model_name: Optional[str] = None,
        starting_page_number: int = 1,
        skip_infer_table_types: Optional[list[str]] = None,
        extract_images_in_pdf: bool = False,
        extract_image_block_types: Optional[list[str]] = None,
        extract_image_block_output_dir: Optional[str] = None,
        extract_image_block_to_payload: bool = False,
    ) -> None:
        self.strategy = select_strategy(strategy)
        self.languages = languages or []
        self.detect_language_per_element = detect_language_per_element
        self.hi_res_model_name = hi_res_model_name
        self.starting_page_number = starting_page_number
        self.skip_infer_table_types = skip_infer_table_types or [
            "pdf", "jpg", "png", "heic"
        ]
        self.extract_images_in_pdf = extract_images_in_pdf
        self.extract_image_block_types = extract_image_block_types
        self.extract_image_block_output_dir = extract_image_block_output_dir
        self.extract_image_block_to_payload = extract_image_block_to_payload

    def partition_file(
        self,
        file_path: str,
        *,
        content_type: Optional[str] = None,
        encoding: Optional[str] = None,
        metadata_filename: Optional[str] = None,
        **kwargs: Any,
    ) -> list[Element]:
        """Partition a document file into structured elements.

        Args:
            file_path: Path to the document file.
            content_type: MIME type override for file type detection.
            encoding: Character encoding for text-based documents.
            metadata_filename: Filename to store in element metadata.
            **kwargs: Additional arguments passed to the partition function.

        Returns:
            Ordered list of typed Element objects with metadata.

        Raises:
            FileNotFoundError: If file_path does not exist.
            ValueError: If the file type is unsupported.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")

        logger.info(
            "Partitioning '%s' with strategy='%s'",
            path.name,
            self.strategy,
        )

        elements = partition(
            filename=str(path),
            content_type=content_type,
            encoding=encoding,
            metadata_filename=metadata_filename,
            strategy=self.strategy,
            languages=self.languages if self.languages else None,
            detect_language_per_element=self.detect_language_per_element,
            hi_res_model_name=self.hi_res_model_name,
            starting_page_number=self.starting_page_number,
            skip_infer_table_types=self.skip_infer_table_types,
            extract_images_in_pdf=self.extract_images_in_pdf,
            extract_image_block_types=self.extract_image_block_types,
            extract_image_block_output_dir=self.extract_image_block_output_dir,
            extract_image_block_to_payload=self.extract_image_block_to_payload,
            **kwargs,
        )

        logger.info(
            "Extracted %d elements from '%s'",
            len(elements),
            path.name,
        )
        self._log_element_summary(elements)

        return elements

    def partition_file_object(
        self,
        file: IO[bytes],
        *,
        content_type: Optional[str] = None,
        encoding: Optional[str] = None,
        metadata_filename: Optional[str] = None,
        **kwargs: Any,
    ) -> list[Element]:
        """Partition a file-like object into structured elements.

        Args:
            file: File-like object opened in binary read mode.
            content_type: MIME type for the document.
            encoding: Character encoding for text-based documents.
            metadata_filename: Filename to store in element metadata.
            **kwargs: Additional arguments passed to the partition function.

        Returns:
            Ordered list of typed Element objects with metadata.
        """
        logger.info(
            "Partitioning file object with strategy='%s'",
            self.strategy,
        )

        elements = partition(
            file=file,
            content_type=content_type,
            encoding=encoding,
            metadata_filename=metadata_filename,
            strategy=self.strategy,
            languages=self.languages if self.languages else None,
            detect_language_per_element=self.detect_language_per_element,
            hi_res_model_name=self.hi_res_model_name,
            starting_page_number=self.starting_page_number,
            skip_infer_table_types=self.skip_infer_table_types,
            extract_images_in_pdf=self.extract_images_in_pdf,
            extract_image_block_types=self.extract_image_block_types,
            extract_image_block_output_dir=self.extract_image_block_output_dir,
            extract_image_block_to_payload=self.extract_image_block_to_payload,
            **kwargs,
        )

        logger.info("Extracted %d elements from file object", len(elements))
        self._log_element_summary(elements)

        return elements

    def partition_url(
        self,
        url: str,
        *,
        headers: Optional[dict[str, str]] = None,
        ssl_verify: bool = True,
        request_timeout: Optional[int] = None,
        content_type: Optional[str] = None,
        **kwargs: Any,
    ) -> list[Element]:
        """Partition a document from a URL into structured elements.

        Args:
            url: URL to fetch the document from.
            headers: HTTP headers for the request.
            ssl_verify: Whether to verify SSL certificates.
            request_timeout: Timeout in seconds for the HTTP request.
            content_type: Expected MIME type of the document.
            **kwargs: Additional arguments passed to the partition function.

        Returns:
            Ordered list of typed Element objects with metadata.
        """
        logger.info(
            "Partitioning document from URL with strategy='%s'",
            self.strategy,
        )

        elements = partition(
            url=url,
            headers=headers or {},
            ssl_verify=ssl_verify,
            request_timeout=request_timeout,
            content_type=content_type,
            strategy=self.strategy,
            languages=self.languages if self.languages else None,
            detect_language_per_element=self.detect_language_per_element,
            hi_res_model_name=self.hi_res_model_name,
            starting_page_number=self.starting_page_number,
            skip_infer_table_types=self.skip_infer_table_types,
            extract_images_in_pdf=self.extract_images_in_pdf,
            extract_image_block_types=self.extract_image_block_types,
            extract_image_block_output_dir=self.extract_image_block_output_dir,
            extract_image_block_to_payload=self.extract_image_block_to_payload,
            **kwargs,
        )

        logger.info("Extracted %d elements from URL", len(elements))
        self._log_element_summary(elements)

        return elements

    @staticmethod
    def _log_element_summary(elements: list[Element]) -> None:
        """Log a summary of element types extracted."""
        type_counts: dict[str, int] = {}
        for el in elements:
            type_name = type(el).__name__
            type_counts[type_name] = type_counts.get(type_name, 0) + 1

        if type_counts:
            summary = ", ".join(
                f"{name}: {count}" for name, count in sorted(type_counts.items())
            )
            logger.info("Element breakdown: %s", summary)
