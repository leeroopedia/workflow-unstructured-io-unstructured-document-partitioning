#!/usr/bin/env python3
"""Batch partition multiple documents in a directory.

Processes all supported documents in an input directory and saves
the structured output to an output directory.

Usage:
    python scripts/batch_partition.py input_dir/ output_dir/
    python scripts/batch_partition.py input_dir/ output_dir/ --strategy fast
    python scripts/batch_partition.py input_dir/ output_dir/ --format csv
    python scripts/batch_partition.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detection.file_type_detector import FileTypeDetector
from src.partitioning.partitioner import DocumentPartitioner
from src.processing.element_processor import ElementProcessor
from src.utils.config import get_partitioning_kwargs, load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Batch partition documents in a directory.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "input_dir",
        help="Directory containing documents to partition.",
    )
    parser.add_argument(
        "output_dir",
        help="Directory for output files.",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to a YAML configuration file.",
    )
    parser.add_argument(
        "--strategy",
        choices=["auto", "fast", "hi_res", "ocr_only"],
        default=None,
        help="Partitioning strategy (overrides config).",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "csv"],
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--recursive", "-r",
        action="store_true",
        help="Recursively process subdirectories.",
    )

    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    if not input_dir.is_dir():
        logger.error("Input directory does not exist: %s", input_dir)
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)

    # Load config and build partitioner
    config = load_config(args.config)
    partitioner_kwargs = get_partitioning_kwargs(config)
    if args.strategy:
        partitioner_kwargs["strategy"] = args.strategy

    partitioner = DocumentPartitioner(**partitioner_kwargs)
    processor = ElementProcessor()
    detector = FileTypeDetector()

    # Collect files
    pattern = "**/*" if args.recursive else "*"
    files = [f for f in input_dir.glob(pattern) if f.is_file()]

    logger.info("Found %d files in %s", len(files), input_dir)

    succeeded = 0
    failed = 0
    skipped = 0

    for file_path in sorted(files):
        # Check if file type is supported
        if not detector.is_supported(file_path=str(file_path)):
            logger.warning("Skipping unsupported file: %s", file_path.name)
            skipped += 1
            continue

        try:
            elements = partitioner.partition_file(str(file_path))

            # Determine output path
            relative = file_path.relative_to(input_dir)
            if args.format == "csv":
                out_path = output_dir / relative.with_suffix(".csv")
            else:
                out_path = output_dir / relative.with_suffix(".json")

            out_path.parent.mkdir(parents=True, exist_ok=True)

            if args.format == "csv":
                processor.save_csv(elements, str(out_path))
            else:
                processor.save_json(elements, str(out_path))

            succeeded += 1

        except Exception as e:
            logger.error("Failed to process %s: %s", file_path.name, e)
            failed += 1

    logger.info(
        "Batch complete: %d succeeded, %d failed, %d skipped",
        succeeded,
        failed,
        skipped,
    )


if __name__ == "__main__":
    main()
