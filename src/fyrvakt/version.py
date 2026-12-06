from importlib.metadata import PackageNotFoundError, version


def application_version() -> str:
    """Return the version embedded in the installed Fyrvakt wheel."""
    try:
        return version("fyrvakt")
    except PackageNotFoundError:
        return "development"
