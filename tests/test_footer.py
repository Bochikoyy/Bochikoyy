from __future__ import annotations

import xml.etree.ElementTree as ET

from src.footer import (
    DEFAULT_CONTACTS,
    DEFAULT_FOOTER_CONFIG,
    load_footer_config,
    render_contact_pill,
    render_status_base,
)


SVG_NS = "http://www.w3.org/2000/svg"


def _assert_accessible_svg(markup: str) -> None:
    root = ET.fromstring(markup)
    assert root.tag == f"{{{SVG_NS}}}svg"
    assert root.attrib.get("role") == "img"
    assert root.attrib.get("aria-label")
    assert root.find(f"{{{SVG_NS}}}title") is not None


def test_status_banner_is_well_formed_and_accessible() -> None:
    _assert_accessible_svg(render_status_base(DEFAULT_FOOTER_CONFIG))


def test_contact_pills_are_well_formed_and_accessible() -> None:
    for contact in DEFAULT_CONTACTS:
        _assert_accessible_svg(render_contact_pill(contact))


def test_missing_config_uses_placeholder_defaults(tmp_path) -> None:
    config = load_footer_config(tmp_path / "missing.json")
    assert config == DEFAULT_FOOTER_CONFIG
    assert config.contacts[0].href == "mailto:placeholder@example.com"
    assert config.contacts[1].href == "https://linkedin.com/in/placeholder"


def test_status_and_pills_include_reduced_motion_fallbacks() -> None:
    status = "".join(render_status_base().split()).lower()
    assert "prefers-reduced-motion:reduce" in status
    assert ".status-dot{animation:none" in status
    for contact in DEFAULT_CONTACTS:
        pill = "".join(render_contact_pill(contact).split()).lower()
        assert "prefers-reduced-motion:reduce" in pill
        assert ".border-sheen{display:none" in pill
