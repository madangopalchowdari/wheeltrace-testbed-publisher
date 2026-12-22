"""A package with one small C function, so that its wheels depend on the platform."""

from wheeltrace_testbed_publisher._sum import add

__all__ = ["add"]
