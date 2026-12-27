"""One checked import per process, shared by all value operations."""
from .runtime import numpy_runtime

np = numpy_runtime()
