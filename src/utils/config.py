"""Configuration loading and validation.

Loads pipeline configuration from YAML files and merges with
command-line overrides.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Optional

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "config" / "default.yaml"


def load_config(config_path: Optional[str] = None) -> dict[str, Any]:
    """Load pipeline configuration from a YAML file.

    Args:
        config_path: Path to a YAML config file. Falls back to
            config/default.yaml if not provided.

    Returns:
        Dictionary of configuration values.

    Raises:
        FileNotFoundError: If the specified config file does not exist.
        yaml.YAMLError: If the config file contains invalid YAML.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    logger.info("Loading configuration from %s", path)

    with open(path, "r") as f:
        config = yaml.safe_load(f) or {}

    return config


def get_partitioning_kwargs(config: dict[str, Any]) -> dict[str, Any]:
    """Extract partitioning keyword arguments from config.

    Maps configuration values to the arguments expected by
    DocumentPartitioner.

    Args:
        config: Full pipeline configuration dictionary.

    Returns:
        Dictionary of keyword arguments for DocumentPartitioner.
    """
    partitioning = config.get("partitioning", {})
    pdf = config.get("pdf", {})

    kwargs: dict[str, Any] = {
        "strategy": partitioning.get("strategy", "auto"),
        "languages": partitioning.get("languages") or None,
        "detect_language_per_element": partitioning.get(
            "detect_language_per_element", False
        ),
        "starting_page_number": partitioning.get("starting_page_number", 1),
        "hi_res_model_name": partitioning.get("hi_res_model_name"),
        "skip_infer_table_types": partitioning.get("skip_infer_table_types"),
        "extract_images_in_pdf": pdf.get("extract_images_in_pdf", False),
        "extract_image_block_types": pdf.get("extract_image_block_types"),
        "extract_image_block_output_dir": pdf.get("extract_image_block_output_dir"),
        "extract_image_block_to_payload": pdf.get(
            "extract_image_block_to_payload", False
        ),
    }

    # Remove None values so defaults from DocumentPartitioner are used
    return {k: v for k, v in kwargs.items() if v is not None}
