from .base import RetailerAdapter


class ZeptoSimulator(RetailerAdapter):
    name = "Zepto"

    def quote(self, requested_items, catalogue):
        from ..services.comparator import build_platform_quote
        return build_platform_quote("zepto", requested_items, catalogue)
