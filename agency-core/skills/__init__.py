"""Thousands of self-tested skills. Load with skills.load_all()."""
from . import core

_LOADED = False


def load_all():
    global _LOADED
    if _LOADED:
        return core.REGISTRY
    from . import (catalog_units, catalog_text, catalog_hash_base_time, catalog_color_calc,
                   catalog_reference, catalog_security, catalog_templates, catalog_apis, catalog_agents)  # noqa: F401
    _LOADED = True
    return core.REGISTRY
