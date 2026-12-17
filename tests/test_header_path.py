import io
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from sphinx.application import Sphinx
from sphinx.util.docutils import docutils_namespace

import nominal_sphinx_theme

# the DOCS link after the Nominal logo (templates/nominal/path.html)
LINK = re.compile(r'<a href="([^"]*)" title="Nominal (docs)"([^>]*)>')
TEMPLATES = Path(nominal_sphinx_theme.__file__).parent / "templates"


def build(tmp_path: Path, conf: str = "") -> Path:
    """Build a small project with a page below its home: its output folder."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(f'extensions = ["myst_parser", "nominal_sphinx_theme"]\nhtml_theme = "shibuya"\n{conf}')
    (src / "index.md").write_text("# Home\n\n```{toctree}\n:hidden:\n\nguide\n```\n")
    (src / "guide.md").write_text("# Guide\n")
    warnings = io.StringIO()
    with docutils_namespace():
        app = Sphinx(src, src, tmp_path / "out", tmp_path / "doctrees", "dirhtml", status=None, warning=warnings, warningiserror=True)
        app.build()
    assert app.statuscode == 0, warnings.getvalue()
    return tmp_path / "out"


def links(page: Path) -> dict[str, tuple[str, str]]:
    return {title: (href, attrs) for href, title, attrs in LINK.findall(page.read_text())}


def test_docs_leads_to_the_hub(tmp_path):
    out = build(tmp_path)
    assert links(out / "index.html") == {"docs": ("../", "")}
    assert links(out / "guide" / "index.html")["docs"] == ("../../", "")


def test_the_hub_link_can_be_set(tmp_path):
    out = build(tmp_path, 'nominal_hub_url = "https://dev.nominal.io/"\n')
    assert links(out / "index.html") == {"docs": ("https://dev.nominal.io/", "")}


def test_without_a_hub_docs_opens_nominal_docs_in_a_new_tab():
    # the docs hub's landing pages call the macro without a hub URL
    macro = Environment(loader=FileSystemLoader(TEMPLATES)).get_template("nominal/path.html").module.docs_path
    page = str(macro("https://example.com/docs/"))
    assert LINK.findall(page) == [
        ("https://example.com/docs/", "docs", ' target="_blank" rel="noopener noreferrer"')
    ]


def test_the_hub_home_links_to_itself(tmp_path):
    # the hub's own home page, at the site's root
    out = build(tmp_path, "nominal_hub_depth = 0\n")
    assert links(out / "index.html")["docs"] == ("./", "")
    assert links(out / "guide" / "index.html")["docs"] == ("../", "")


OPEN_APP = re.compile(r'<a class="nominal-btn nominal-btn-filled" href="([^"]*)">Open app</a>')


def test_open_app_leads_to_the_hubs_instance_page(tmp_path):
    out = build(tmp_path)
    assert OPEN_APP.findall((out / "guide" / "index.html").read_text()) == ["../../open-app/"]
    (tmp_path / "set").mkdir()
    out = build(tmp_path / "set", 'nominal_hub_url = "https://docs.nominal.io/"\n')
    assert OPEN_APP.findall((out / "index.html").read_text()) == ["https://docs.nominal.io/open-app/"]


FAQ = re.compile(r'<a class="nominal-btn" href="([^"]*)">FAQ</a>')


def test_faq_shows_only_when_named_and_leads_to_the_hubs_faq(tmp_path):
    out = build(tmp_path)
    assert FAQ.findall((out / "index.html").read_text()) == []
    (tmp_path / "named").mkdir()
    out = build(tmp_path / "named", 'nominal_header_buttons = ["faq", "open-app"]\n')
    assert FAQ.findall((out / "guide" / "index.html").read_text()) == ["../../app-guides/faq/"]


def test_header_parts_can_be_left_out(tmp_path):
    page = build(tmp_path, 'project = "Demo"\n').joinpath("index.html").read_text()
    assert 'class="sy-head-brand"' in page and 'class="searchbox' in page
    assert page.count('<a class="nominal-btn') == 3
    conf = 'project = "Demo"\nnominal_header_project = False\nnominal_header_search = False\nnominal_header_buttons = ["open-app"]\n'
    (tmp_path / "off").mkdir()
    page = build(tmp_path / "off", conf).joinpath("index.html").read_text()
    assert 'class="sy-head-brand"' not in page and 'class="searchbox' not in page
    assert page.count('<a class="nominal-btn') == 1 and "Open app</a>" in page
