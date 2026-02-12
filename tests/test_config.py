"""Tests for configuration loading."""

import pytest
from pathlib import Path

from src.utils.config import load_config, get_partitioning_kwargs


def test_load_default_config():
    config = load_config()
    assert isinstance(config, dict)
    assert "partitioning" in config
    assert "output" in config


def test_load_default_config_has_strategy():
    config = load_config()
    assert config["partitioning"]["strategy"] == "auto"


def test_load_config_missing_file():
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path.yaml")


def test_get_partitioning_kwargs():
    config = load_config()
    kwargs = get_partitioning_kwargs(config)
    assert "strategy" in kwargs
    assert kwargs["strategy"] == "auto"


def test_get_partitioning_kwargs_empty_config():
    kwargs = get_partitioning_kwargs({})
    assert kwargs.get("strategy", "auto") == "auto"
