"""The audited boundary for Studio process configuration and secrets."""
import os


def get(name, default=None):
    return os.environ.get(name, default)


def present(name):
    return bool(os.environ.get(name))


def snapshot():
    return dict(os.environ)


def prefixed(prefixes):
    return {key: value for key, value in os.environ.items() if key.startswith(tuple(prefixes))}


def with_values(**values):
    env = snapshot()
    env.update({key: str(value) for key, value in values.items()})
    return env


def set_process_value(name, value):
    os.environ[name] = str(value)
