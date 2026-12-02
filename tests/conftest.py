"""Fixtures shared by the tests."""

import pytest


@pytest.fixture(autouse=True)
def no_mathematica(monkeypatch):
    """The builds of the tests write no UFO (no FeynRules run), whatever is installed."""
    monkeypatch.setattr('uvbuilder.ufo.missing', lambda wolframscript, feynrules: 'not in the tests')
