"""File type detection module.

Provides utilities for detecting document file types using libmagic
and routing them to appropriate partitioners.
"""

from src.detection.file_type_detector import FileTypeDetector, detect_file_type

__all__ = ["FileTypeDetector", "detect_file_type"]
