"""File type detection using libmagic and content-type headers.

Detects document file types and maps them to the appropriate partitioner
function within the Unstructured library.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import IO, Optional

from unstructured.file_utils.filetype import detect_filetype
from unstructured.file_utils.model import FileType

logger = logging.getLogger(__name__)

# Mapping of FileType to human-readable format names
FILE_TYPE_LABELS: dict[FileType, str] = {
    FileType.PDF: "PDF",
    FileType.DOCX: "Microsoft Word (DOCX)",
    FileType.DOC: "Microsoft Word (DOC)",
    FileType.PPTX: "Microsoft PowerPoint (PPTX)",
    FileType.PPT: "Microsoft PowerPoint (PPT)",
    FileType.XLSX: "Microsoft Excel (XLSX)",
    FileType.XLS: "Microsoft Excel (XLS)",
    FileType.HTML: "HTML",
    FileType.TXT: "Plain Text",
    FileType.CSV: "CSV",
    FileType.TSV: "TSV",
    FileType.MD: "Markdown",
    FileType.RST: "reStructuredText",
    FileType.RTF: "Rich Text Format",
    FileType.EPUB: "EPUB",
    FileType.ODT: "OpenDocument Text",
    FileType.XML: "XML",
    FileType.EML: "Email (EML)",
    FileType.MSG: "Outlook Message (MSG)",
    FileType.JSON: "JSON",
    FileType.JPG: "JPEG Image",
    FileType.PNG: "PNG Image",
    FileType.BMP: "BMP Image",
    FileType.HEIC: "HEIC Image",
    FileType.TIFF: "TIFF Image",
}


class FileTypeDetector:
    """Detects and validates document file types.

    Uses libmagic for content-based detection with fallback to file extension.

    Args:
        content_type: Optional MIME type to override auto-detection.
        encoding: Character encoding for text-based documents. Defaults to "utf-8".

    Example:
        >>> detector = FileTypeDetector()
        >>> file_type = detector.detect("document.pdf")
        >>> print(file_type)
        FileType.PDF
    """

    def __init__(
        self,
        content_type: Optional[str] = None,
        encoding: Optional[str] = None,
    ) -> None:
        self.content_type = content_type
        self.encoding = encoding

    def detect(
        self,
        file_path: Optional[str] = None,
        file: Optional[IO[bytes]] = None,
    ) -> FileType:
        """Detect the file type of a document.

        Args:
            file_path: Path to the document file on disk.
            file: File-like object opened in binary mode.

        Returns:
            A FileType enum member representing the detected type.

        Raises:
            ValueError: If neither file_path nor file is provided.
        """
        if file_path is None and file is None:
            raise ValueError("Either file_path or file must be provided.")

        file_type = detect_filetype(
            file_path=file_path,
            file=file,
            encoding=self.encoding,
            content_type=self.content_type,
        )

        label = FILE_TYPE_LABELS.get(file_type, file_type.name)
        source = file_path or "<file object>"
        logger.info("Detected file type: %s for %s", label, source)

        if file_type == FileType.UNK:
            logger.warning(
                "Could not determine file type for %s. "
                "Consider providing content_type explicitly.",
                source,
            )

        return file_type

    def is_supported(
        self,
        file_path: Optional[str] = None,
        file: Optional[IO[bytes]] = None,
    ) -> bool:
        """Check whether the detected file type is supported for partitioning.

        Args:
            file_path: Path to the document file on disk.
            file: File-like object opened in binary mode.

        Returns:
            True if the file type has a known partitioner, False otherwise.
        """
        file_type = self.detect(file_path=file_path, file=file)
        return file_type != FileType.UNK and file_type != FileType.EMPTY


def detect_file_type(
    file_path: str,
    content_type: Optional[str] = None,
    encoding: Optional[str] = None,
) -> FileType:
    """Convenience function to detect a file's type.

    Args:
        file_path: Path to the document file.
        content_type: Optional MIME type override.
        encoding: Character encoding for text-based files.

    Returns:
        A FileType enum member.
    """
    detector = FileTypeDetector(content_type=content_type, encoding=encoding)
    return detector.detect(file_path=file_path)
