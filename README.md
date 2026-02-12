# Unstructured Document Partitioning

> Transform raw documents (PDF, DOCX, HTML, images, and 20+ other formats) into structured, typed elements using the Unstructured partition pipeline.

## Overview

### What is this?

A ready-to-use pipeline for extracting structured content from unstructured documents. Point it at a PDF, Word document, HTML page, or image, and it returns a clean list of typed elements — titles, paragraphs, tables, list items, and more — each with rich metadata like page numbers, coordinates, and language information.

### Why use this?

Manually parsing documents is fragile and format-specific. This pipeline wraps the [Unstructured](https://github.com/Unstructured-IO/unstructured) library into a clean, configurable workflow that handles file type detection, strategy selection, partitioning, and output serialization. It saves you from writing boilerplate detection and routing code for each document format.

### When to use this?

Use this pipeline when you need to:

- Extract text and structure from documents for search indexing or RAG pipelines
- Convert documents into structured data for downstream NLP processing
- Batch process a directory of mixed-format documents
- Detect and classify document elements (titles, tables, images, etc.)

**Example use cases:**
- Building a knowledge base from a collection of PDFs and Word documents
- Preprocessing documents for a retrieval-augmented generation (RAG) system
- Extracting tables from financial reports
- Converting scanned documents to structured text via OCR

---

## Quick Start

### Prerequisites

- Python 3.10+
- System libraries for full format support:
  - `libmagic` (file type detection)
  - `poppler-utils` (PDF rendering)
  - `tesseract-ocr` (OCR support)
  - `libreoffice` (DOC/PPT/ODT conversion)

On Ubuntu/Debian:
```bash
sudo apt-get install -y libmagic-dev poppler-utils tesseract-ocr libreoffice
```

On macOS:
```bash
brew install libmagic poppler tesseract libreoffice
```

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-unstructured-io-unstructured-document-partitioning.git
cd workflow-unstructured-io-unstructured-document-partitioning
pip install -r requirements.txt
```

### Basic Usage

```bash
# Partition a single document (output JSON to stdout)
python scripts/run_partition.py document.pdf

# Use a specific strategy
python scripts/run_partition.py document.pdf --strategy hi_res

# Save output to a file
python scripts/run_partition.py document.pdf --output output/result.json

# Get a summary of element types
python scripts/run_partition.py document.pdf --format summary

# Batch process a directory
python scripts/batch_partition.py input_docs/ output/ --strategy fast
```

---

## Project Structure

```
workflow-unstructured-io-unstructured-document-partitioning/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml            # Default pipeline configuration
├── src/
│   ├── __init__.py
│   ├── detection/              # Step 2: File type detection
│   │   ├── __init__.py
│   │   └── file_type_detector.py
│   ├── partitioning/           # Steps 3-4: Strategy selection & partitioning
│   │   ├── __init__.py
│   │   ├── strategies.py
│   │   └── partitioner.py
│   ├── processing/             # Step 5: Element processing & serialization
│   │   ├── __init__.py
│   │   └── element_processor.py
│   └── utils/                  # Configuration and helpers
│       ├── __init__.py
│       └── config.py
├── scripts/
│   ├── run_partition.py        # Main entry point: partition a single document
│   ├── detect_filetype.py      # Detect file types without partitioning
│   └── batch_partition.py      # Batch process a directory of documents
├── examples/
│   └── basic_usage.py          # Programmatic usage examples
└── tests/
    ├── __init__.py
    ├── test_strategies.py
    ├── test_config.py
    └── test_element_processor.py
```

**Why this structure?** The pipeline follows the workflow's five execution steps — environment setup, file type detection, strategy selection, document partitioning, and element processing. Each step maps to a module under `src/`, making it straightforward to understand and extend. Scripts provide CLI entry points, while the `src/` modules can be imported directly for programmatic use.

---

## Configuration

Pipeline behavior is controlled via YAML configuration files. The default config is at `config/default.yaml`.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `partitioning.strategy` | Partition strategy: `auto`, `fast`, `hi_res`, `ocr_only` | `auto` |
| `partitioning.languages` | Document languages (ISO 639-1 codes) | `[]` (auto-detect) |
| `partitioning.detect_language_per_element` | Per-element language detection | `false` |
| `partitioning.starting_page_number` | Page number offset for first page | `1` |
| `partitioning.skip_infer_table_types` | File types to skip table inference | `[pdf, jpg, png, heic]` |
| `partitioning.hi_res_model_name` | Layout detection model for hi_res | `null` (default model) |
| `pdf.extract_images_in_pdf` | Extract embedded images (hi_res only) | `false` |
| `pdf.extract_image_block_types` | Element types to extract images for | `null` |
| `pdf.extract_image_block_to_payload` | Store images as base64 in metadata | `false` |
| `output.format` | Output format: `json`, `dict`, `csv` | `json` |
| `output.indent` | JSON indentation | `4` |

### Using a Custom Config

```bash
python scripts/run_partition.py document.pdf --config config/my_config.yaml
```

CLI arguments override config file values:

```bash
python scripts/run_partition.py document.pdf --config config/default.yaml --strategy hi_res
```

---

## Detailed Usage

### Partitioning Strategies

| Strategy | Speed | Accuracy | Best For |
|----------|-------|----------|----------|
| `auto` | Varies | Varies | General use — selects best strategy per format |
| `fast` | Fast | Good | High throughput, text-heavy documents |
| `hi_res` | Slow | Best | Layout-sensitive documents, table extraction |
| `ocr_only` | Slow | Good | Scanned documents, images without embedded text |

### Single Document

```bash
# Auto strategy (default)
python scripts/run_partition.py report.pdf

# Fast extraction for a Word document
python scripts/run_partition.py notes.docx --strategy fast

# Hi-res for precise layout analysis
python scripts/run_partition.py financial_report.pdf --strategy hi_res

# OCR a scanned document
python scripts/run_partition.py scanned.png --strategy ocr_only

# Specify document languages
python scripts/run_partition.py document.pdf --languages en es

# Save as CSV
python scripts/run_partition.py document.pdf --format csv --output output/result.csv
```

### Batch Processing

```bash
# Process all files in a directory
python scripts/batch_partition.py ./documents/ ./output/

# Recursive processing with fast strategy
python scripts/batch_partition.py ./documents/ ./output/ --recursive --strategy fast

# Output as CSV
python scripts/batch_partition.py ./documents/ ./output/ --format csv
```

### File Type Detection

```bash
# Check file types before processing
python scripts/detect_filetype.py report.pdf document.docx image.png
```

### Programmatic Usage

```python
from src.partitioning.partitioner import DocumentPartitioner
from src.processing.element_processor import ElementProcessor
from unstructured.documents.elements import Title, NarrativeText, Table

# Partition a document
partitioner = DocumentPartitioner(strategy="auto")
elements = partitioner.partition_file("report.pdf")

# Inspect elements
processor = ElementProcessor()
summary = processor.get_element_summary(elements)
print(summary)  # {'NarrativeText': 45, 'Title': 8, 'Table': 3, ...}

# Filter by type
titles = ElementProcessor.filter_by_type(elements, [Title])
tables = ElementProcessor.filter_by_type(elements, [Table])

# Serialize to JSON
processor.save_json(elements, "output/result.json")

# Partition from URL
elements = partitioner.partition_url("https://example.com/doc.pdf")
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The codebase uses type hints throughout. Format with:

```bash
pip install ruff
ruff check src/ scripts/ tests/
ruff format src/ scripts/ tests/
```

---

## References

- [Unstructured GitHub Repository](https://github.com/Unstructured-IO/unstructured)
- [Unstructured Documentation](https://docs.unstructured.io)
- [Partitioning Guide](https://docs.unstructured.io/open-source/core-functionality/partitioning)

---

## License

This project is licensed under the Apache License 2.0. See the Unstructured library's [LICENSE](https://github.com/Unstructured-IO/unstructured/blob/main/LICENSE.md) for details on the underlying library.
