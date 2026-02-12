#!/usr/bin/env python3
"""Basic usage examples for the Document Partitioning pipeline.

Demonstrates how to use the pipeline programmatically for common
document processing tasks.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from unstructured.documents.elements import NarrativeText, Table, Title

from src.partitioning.partitioner import DocumentPartitioner
from src.processing.element_processor import ElementProcessor


def example_partition_file(file_path: str) -> None:
    """Partition a local file and print results."""
    print(f"\n--- Partitioning: {file_path} ---\n")

    # Create partitioner with default settings
    partitioner = DocumentPartitioner(strategy="auto")

    # Partition the document
    elements = partitioner.partition_file(file_path)

    # Show summary
    processor = ElementProcessor()
    summary = processor.get_element_summary(elements)
    print(f"Extracted {sum(summary.values())} elements:")
    for type_name, count in summary.items():
        print(f"  {type_name}: {count}")

    # Print first few elements
    print("\nFirst 5 elements:")
    for el in elements[:5]:
        text_preview = el.text[:100] if hasattr(el, "text") else "(no text)"
        print(f"  [{type(el).__name__}] {text_preview}")


def example_filter_elements(file_path: str) -> None:
    """Partition and filter elements by type."""
    print(f"\n--- Filtering elements from: {file_path} ---\n")

    partitioner = DocumentPartitioner(strategy="fast")
    elements = partitioner.partition_file(file_path)

    # Filter for titles only
    titles = ElementProcessor.filter_by_type(elements, [Title])
    print(f"Found {len(titles)} titles:")
    for t in titles[:10]:
        print(f"  - {t.text}")

    # Filter for narrative text
    narratives = ElementProcessor.filter_by_type(elements, [NarrativeText])
    print(f"\nFound {len(narratives)} narrative text elements")

    # Filter for tables
    tables = ElementProcessor.filter_by_type(elements, [Table])
    print(f"Found {len(tables)} tables")


def example_save_output(file_path: str, output_path: str) -> None:
    """Partition a document and save output as JSON."""
    print(f"\n--- Saving output to: {output_path} ---\n")

    partitioner = DocumentPartitioner(strategy="auto")
    elements = partitioner.partition_file(file_path)

    processor = ElementProcessor(indent=2)
    processor.save_json(elements, output_path)
    print(f"Saved {len(elements)} elements to {output_path}")


def example_hi_res_partition(file_path: str) -> None:
    """Partition with hi_res strategy for layout-aware extraction."""
    print(f"\n--- Hi-res partitioning: {file_path} ---\n")

    partitioner = DocumentPartitioner(
        strategy="hi_res",
        extract_images_in_pdf=False,
    )
    elements = partitioner.partition_file(file_path)

    # Check for coordinate metadata (available in hi_res mode)
    elements_with_coords = [
        el for el in elements
        if el.metadata.coordinates is not None
    ]
    print(f"Elements with coordinates: {len(elements_with_coords)}/{len(elements)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python examples/basic_usage.py <document_path>")
        print("\nExamples:")
        print("  python examples/basic_usage.py report.pdf")
        print("  python examples/basic_usage.py document.docx")
        sys.exit(1)

    doc_path = sys.argv[1]

    if not Path(doc_path).exists():
        print(f"File not found: {doc_path}")
        sys.exit(1)

    example_partition_file(doc_path)
    example_filter_elements(doc_path)
