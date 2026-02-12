"""Document partitioning module.

Provides strategy selection and document partitioning using the
Unstructured partition API.
"""

from src.partitioning.partitioner import DocumentPartitioner
from src.partitioning.strategies import PartitioningStrategy

__all__ = ["DocumentPartitioner", "PartitioningStrategy"]
