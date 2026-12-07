"""Small route registry used to keep new Studio APIs out of ui.py."""
_POST = {}


def post(path):
    def register(handler):
        if path in _POST:
            raise ValueError(f"duplicate Studio route: {path}")
        _POST[path] = handler
        return handler
    return register


def dispatch_post(path, context):
    handler = _POST.get(path)
    return handler(context) if handler else None


def registered():
    return {"POST": sorted(_POST)}
