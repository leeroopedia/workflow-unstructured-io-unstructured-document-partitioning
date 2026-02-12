#!/usr/bin/env python3
"""Detect the file type of one or more documents.

Useful for verifying which partitioner will be used before running
the full pipeline.

Usage:
    python scripts/detect_filetype.py document.pdf
    python scripts/detect_filetype.py *.pdf *.docx
    python scripts/detect_filetype.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detection.file_type_detector import FILE_TYPE_LABELS, FileTypeDetector

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detect document file types using libmagic.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "files",
        nargs="+",
        help="One or more file paths to detect.",
    )
    parser.add_argument(
        "--content-type",
        default=None,
        help="Override file type detection with a MIME type.",
    )
    args = parser.parse_args()

    detector = FileTypeDetector(content_type=args.content_type)

    for file_path in args.files:
        path = Path(file_path)
        if not path.exists():
            logger.warning("File not found: %s", file_path)
            continue

        file_type = detector.detect(file_path=str(path))
        label = FILE_TYPE_LABELS.get(file_type, file_type.name)
        supported = detector.is_supported(file_path=str(path))

        print(f"{path.name}: {label} (MIME: {file_type.mime_type}, supported: {supported})")


if __name__ == "__main__":
    main()
