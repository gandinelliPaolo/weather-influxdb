"""Reading configuration: values by key from a JSON file or the environment,
and classes named in a configuration file.

A small, reusable package with no dependency on any project. Code that needs
configuration depends on :class:`ConfigSource`; only the place that wires the
objects together chooses the concrete source.
"""

from .class_loader import ClassLoader
from .config_source import ConfigSource
from .env_config import EnvConfig
from .json_config import JsonConfig

__all__ = ["ClassLoader", "ConfigSource", "EnvConfig", "JsonConfig"]
