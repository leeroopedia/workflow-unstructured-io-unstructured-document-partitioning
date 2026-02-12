"""Tests for partitioning strategy selection."""

import pytest

from src.partitioning.strategies import PartitioningStrategy, select_strategy


def test_strategy_from_string_valid():
    assert PartitioningStrategy.from_string("auto") == PartitioningStrategy.AUTO
    assert PartitioningStrategy.from_string("fast") == PartitioningStrategy.FAST
    assert PartitioningStrategy.from_string("hi_res") == PartitioningStrategy.HI_RES
    assert PartitioningStrategy.from_string("ocr_only") == PartitioningStrategy.OCR_ONLY


def test_strategy_from_string_case_insensitive():
    assert PartitioningStrategy.from_string("AUTO") == PartitioningStrategy.AUTO
    assert PartitioningStrategy.from_string("Fast") == PartitioningStrategy.FAST


def test_strategy_from_string_invalid():
    with pytest.raises(ValueError, match="Unknown strategy"):
        PartitioningStrategy.from_string("invalid")


def test_strategy_description():
    for strategy in PartitioningStrategy:
        desc = strategy.description
        assert isinstance(desc, str)
        assert len(desc) > 0


def test_select_strategy_returns_string():
    result = select_strategy("auto")
    assert result == "auto"
    assert isinstance(result, str)
