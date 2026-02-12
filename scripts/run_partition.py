#!/usr/bin/env python3
"""Partition a document into structured elements.

This is the main entry point for the Document Partitioning pipeline.
It accepts a document file (or URL) and outputs structured elements
in JSON, CSV, or summary format.

Usage:
    python scripts/run_partition.py document.pdf
    python scripts/run_partition.py document.pdf --strategy hi_res
    python scripts/run_partition.py document.pdf --output output/result.json
    python scripts/run_partition.py document.pdf --config config/default.yaml
    python scripts/run_partition.py --url https://example.com/doc.pdf
    python scripts/run_partition.py document.pdf --format csv --output output/result.csv
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.partitioning.partitioner import DocumentPartitioner
from src.processing.element_processor import ElementProcessor
from src.utils.config import get_partitioning_kwargs, load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Partition unstructured documents into typed elements.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Input source (positional or --url)
    parser.add_argument(
        "file",
        nargs="?",
        help="Path to the document file to partition.",
    )
    parser.add_argument(
        "--url",
        help="URL of a remote document to partition.",
    )

    # Configuration
    parser.add_argument(
        "--config",
        default=None,
        help="Path to a YAML configuration file (default: config/default.yaml).",
    )
    parser.add_argument(
        "--strategy",
        choices=["auto", "fast", "hi_res", "ocr_only"],
        default=None,
        help="Partitioning strategy (overrides config file).",
    )
    parser.add_argument(
        "--languages",
        nargs="*",
        default=None,
        help="Languages present in the document (ISO 639-1 codes).",
    )
    parser.add_argument(
        "--hi-res-model",
        default=None,
        dest="hi_res_model_name",
        help="Layout detection model name for hi_res strategy.",
    )
    parser.add_argument(
        "--starting-page",
        type=int,
        default=None,
        dest="starting_page_number",
        help="Page number for the first page.",
    )

    # Output
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path. Prints to stdout if not specified.",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "csv", "summary"],
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=None,
        help="JSON indentation level (default: 4).",
    )

    # Verbosity
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug logging.",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress info logging (errors only).",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Configure logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    elif args.quiet:
        logging.getLogger().setLevel(logging.ERROR)

    # Validate input
    if not args.file and not args.url:
        logger.error("Please provide a file path or --url.")
        sys.exit(1)

    # Load config
    config = load_config(args.config)

    # Build partitioner kwargs from config, then override with CLI args
    partitioner_kwargs = get_partitioning_kwargs(config)

    if args.strategy is not None:
        partitioner_kwargs["strategy"] = args.strategy
    if args.languages is not None:
        partitioner_kwargs["languages"] = args.languages
    if args.hi_res_model_name is not None:
        partitioner_kwargs["hi_res_model_name"] = args.hi_res_model_name
    if args.starting_page_number is not None:
        partitioner_kwargs["starting_page_number"] = args.starting_page_number

    # Create partitioner
    partitioner = DocumentPartitioner(**partitioner_kwargs)

    # Run partitioning
    logger.info("Starting document partitioning pipeline...")

    if args.url:
        elements = partitioner.partition_url(args.url)
    else:
        elements = partitioner.partition_file(args.file)

    # Process output
    output_config = config.get("output", {})
    indent = args.indent or output_config.get("indent", 4)
    encoding = output_config.get("encoding", "utf-8")

    processor = ElementProcessor(indent=indent, encoding=encoding)

    if args.format == "summary":
        summary = processor.get_element_summary(elements)
        print(f"\nPartitioned {sum(summary.values())} elements:\n")
        for type_name, count in summary.items():
            print(f"  {type_name}: {count}")
        print()
    elif args.format == "csv":
        if args.output:
            processor.save_csv(elements, args.output)
            logger.info("Output saved to %s", args.output)
        else:
            # Print CSV to stdout
            import csv
            import io

            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["element_id", "type", "text", "page_number", "filename"])
            for el in elements:
                writer.writerow([
                    el.id,
                    type(el).__name__,
                    el.text if hasattr(el, "text") else "",
                    getattr(el.metadata, "page_number", ""),
                    getattr(el.metadata, "filename", ""),
                ])
            print(buf.getvalue())
    else:
        # JSON output
        if args.output:
            processor.save_json(elements, args.output)
            logger.info("Output saved to %s", args.output)
        else:
            print(processor.to_json(elements))

    logger.info("Pipeline completed successfully!")


if __name__ == "__main__":
    main()
