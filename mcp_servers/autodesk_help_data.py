"""Pure-Python logic for the Autodesk Product Help stub tools.

Kept separate from the MCP server wrapper so the logic is unit-testable
WITHOUT the `mcp` library installed. In Phase 2 this stub is replaced by the
real Autodesk Product Help MCP server; these functions are the illustrative
sample responses used for local development and demos.

DISCLAIMER: Sample data for a portfolio demonstration. It does NOT reflect
Autodesk's real system requirements, help content, or current information.
"""
from __future__ import annotations

# Illustrative sample data keyed by a normalised product name.
_HELP_DB = {
    "revit": {
        "system_requirements": (
            "Autodesk Revit (sample requirements): Windows 11 64-bit; "
            "16 GB RAM minimum (32 GB recommended); DirectX 12 GPU with 4 GB VRAM; "
            "30 GB free disk."
        ),
        "install": (
            "Install Revit via the Autodesk Access / Company Portal deployment. "
            "Ensure your named-user licence is assigned before first launch."
        ),
        "troubleshooting": (
            "If Revit crashes on startup: clear the journals folder, disable "
            "recently added add-ins, and confirm the graphics driver is certified."
        ),
    },
    "navisworks": {
        "system_requirements": (
            "Autodesk Navisworks Manage (sample requirements): Windows 11 64-bit; "
            "8 GB RAM minimum (16 GB+ for large federated models); 15 GB free disk."
        ),
        "install": (
            "Deploy Navisworks Manage through Company Portal. The NWC exporters "
            "install automatically for detected Autodesk authoring tools."
        ),
        "troubleshooting": (
            "If clash detection is slow, split large models into appended NWF sets "
            "and enable 'override element colours' sparingly."
        ),
    },
    "civil 3d": {
        "system_requirements": (
            "Autodesk Civil 3D (sample requirements): Windows 11 64-bit; "
            "16 GB RAM minimum (32 GB recommended for large corridors); 20 GB free disk."
        ),
        "install": "Deploy Civil 3D via Company Portal; it includes the AutoCAD base.",
        "troubleshooting": (
            "If corridor rebuilds are slow, reduce region frequency and freeze "
            "unused feature line styles."
        ),
    },
}

_ALIASES = {
    "revit": "revit",
    "autodesk revit": "revit",
    "navisworks": "navisworks",
    "navisworks manage": "navisworks",
    "civil3d": "civil 3d",
    "civil 3d": "civil 3d",
    "autodesk civil 3d": "civil 3d",
}


def _normalise(product: str) -> str | None:
    key = product.strip().lower()
    if key in _ALIASES:
        return _ALIASES[key]
    for alias, canonical in _ALIASES.items():
        if alias in key:
            return canonical
    return None


def search_autodesk_help(query: str) -> str:
    """Return sample Autodesk help content matching a free-text query.

    Mimics the Autodesk Product Help MCP server: given a natural-language
    query, return relevant help text (requirements / install / troubleshooting).
    """
    canonical = _normalise(query)
    if canonical is None:
        return (
            "No matching Autodesk Product Help article found for that query "
            "(stub). Try naming a product such as Revit, Navisworks, or Civil 3D."
        )
    entry = _HELP_DB[canonical]
    q = query.lower()
    if "install" in q or "deploy" in q:
        section = entry["install"]
        topic = "installation"
    elif any(w in q for w in ("crash", "slow", "error", "troubleshoot", "fix")):
        section = entry["troubleshooting"]
        topic = "troubleshooting"
    elif any(w in q for w in ("requirement", "spec", "ram", "gpu", "run", "hardware")):
        section = entry["system_requirements"]
        topic = "system requirements"
    else:
        # Default: return system requirements as the most discovery-relevant.
        section = entry["system_requirements"]
        topic = "system requirements"
    return f"[Autodesk Product Help - {canonical.title()} {topic}] {section}"


def get_product_system_requirements(product: str) -> str:
    """Return sample system requirements for a named Autodesk product."""
    canonical = _normalise(product)
    if canonical is None:
        return (
            f"No system-requirements entry for {product!r} (stub). "
            "Known products: Revit, Navisworks, Civil 3D."
        )
    return f"[Autodesk Product Help] {_HELP_DB[canonical]['system_requirements']}"
