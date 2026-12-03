import io
import re
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.util.docutils import docutils_namespace

# a page's description in its <head> (templates/partials/extra-head.html)
DESCRIPTION = re.compile(r'<meta content="([^"]*)" name="description" ?/?>')
GUIDE = """---
myst:
  html_meta:
    description: "How to stream data to Nominal and check that it arrived."
---

# Guide
"""


def build(tmp_path: Path) -> Path:
    """Build a project whose guide page sets a description and whose home page doesn't: its output folder."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('extensions = ["myst_parser", "nominal_sphinx_theme"]\nhtml_theme = "shibuya"\n')
    (src / "index.md").write_text("# Home\n\n```{toctree}\n:hidden:\n\nguide\n```\n")
    (src / "guide.md").write_text(GUIDE)
    warnings = io.StringIO()
    with docutils_namespace():
        app = Sphinx(src, src, tmp_path / "out", tmp_path / "doctrees", "dirhtml", status=None, warning=warnings, warningiserror=True)
        app.build()
    assert app.statuscode == 0, warnings.getvalue()
    return tmp_path / "out"


def descriptions(page: Path) -> list[str]:
    head = page.read_text().split("</head>", 1)[0]
    return DESCRIPTION.findall(head)


def test_a_pages_html_meta_is_in_its_head(tmp_path):
    out = build(tmp_path)
    assert descriptions(out / "guide" / "index.html") == ["How to stream data to Nominal and check that it arrived."]


def test_a_page_without_html_meta_has_no_description(tmp_path):
    out = build(tmp_path)
    assert descriptions(out / "index.html") == []
