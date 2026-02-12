"""Tests for element processing utilities."""

from unittest.mock import MagicMock

from unstructured.documents.elements import (
    Element,
    ElementMetadata,
    NarrativeText,
    Title,
)

from src.processing.element_processor import ElementProcessor


def _make_elements():
    """Create sample elements for testing."""
    return [
        Title(text="Introduction", metadata=ElementMetadata(page_number=1)),
        NarrativeText(text="This is the body text.", metadata=ElementMetadata(page_number=1)),
        Title(text="Conclusion", metadata=ElementMetadata(page_number=2)),
        NarrativeText(text="Final remarks.", metadata=ElementMetadata(page_number=2)),
    ]


def test_filter_by_type_titles():
    elements = _make_elements()
    titles = ElementProcessor.filter_by_type(elements, [Title])
    assert len(titles) == 2
    assert all(isinstance(el, Title) for el in titles)


def test_filter_by_type_narrative():
    elements = _make_elements()
    narratives = ElementProcessor.filter_by_type(elements, [NarrativeText])
    assert len(narratives) == 2


def test_filter_by_type_multiple():
    elements = _make_elements()
    result = ElementProcessor.filter_by_type(elements, [Title, NarrativeText])
    assert len(result) == 4


def test_get_element_summary():
    elements = _make_elements()
    summary = ElementProcessor.get_element_summary(elements)
    assert summary["Title"] == 2
    assert summary["NarrativeText"] == 2


def test_to_dicts():
    elements = _make_elements()
    processor = ElementProcessor()
    dicts = processor.to_dicts(elements)
    assert len(dicts) == 4
    assert all(isinstance(d, dict) for d in dicts)


def test_to_json():
    elements = _make_elements()
    processor = ElementProcessor()
    json_str = processor.to_json(elements)
    assert isinstance(json_str, str)
    assert "Introduction" in json_str
