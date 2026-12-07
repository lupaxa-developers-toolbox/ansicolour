"""Version information for the ``lupaxa.ansicolour`` package."""

from __future__ import annotations

__version__ = "0.1.0-rc1"


def get_version() -> str:
    """Return the current package version string.

    Returns
    -------
    str
        The semantic version of this distribution.

    Examples
    --------
    >>> from lupaxa.ansicolour import get_version
    >>> isinstance(get_version(), str)
    True
    """
    return __version__
