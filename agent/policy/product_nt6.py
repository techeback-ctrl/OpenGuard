"""Read the reviewed product DNS exceptions from the verified Agent cache.

This does not enable a resolver or grant network permission. The synthetic
Lab resolver deliberately does not consume this product catalog.
"""
from shared.domain_categories import normalize
from shared.nt6 import validate_catalog


class ProductNt6:
    def __init__(self, verified_cache):
        self.cache = verified_cache

    def snapshot(self):
        value = self.cache.current()
        catalog = value["safety_constraints"].get("nt6_catalog") if value else None
        return validate_catalog(catalog) if catalog is not None else None

    def is_exempt(self, qname):
        catalog = self.snapshot()
        try:
            name = normalize(qname)
        except ValueError:
            return False
        return bool(catalog and any(entry["host"] == name for entry in catalog["entries"]))

    def decision(self, qname, ordinary_policy):
        """Product policy entry point: only exact approved hosts outrank restrictions."""
        if self.is_exempt(qname):
            return "safety"
        return ordinary_policy(qname)
