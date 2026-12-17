"""Nominal's look for Sphinx docs: the Shibuya theme, styled like instro's docs.

In a project's conf.py::

    from nominal_sphinx_theme import theme_options

    extensions = [..., "nominal_sphinx_theme"]
    html_theme = "shibuya"
    html_theme_options = theme_options(
        github_url="https://github.com/nominal-io/instro",
        light_logo="_static/logo/instro-logo-solid-black.svg",  # the project's own logo, if it has one
        dark_logo="_static/logo/instro-logo-solid-white.svg",
    )

The header shows the Nominal logo, reading NOMINAL / DEV, then the project's logo (or its name). NOMINAL
links to nominal.io, and DOCS to the docs hub's home page. Projects published on their own, outside the
docs hub, set ``nominal_hub_url = "https://dev.nominal.io/"`` so DOCS leads there.

Tabs: each ``nav_links`` entry pointing at a page in a folder (``{"title": "Examples", "url":
"examples/index"}``) is a section: pages in that folder belong to it, and every other page to the
tab without a folder (``"index"``). The current tab is underlined, and the left sidebar shows only
its toctree groups, so give each section its own captioned, hidden toctree in the root document.
Set ``nominal_section_sidebar = False`` to keep the full sidebar.

Folding: ``nominal_sidebar_open`` makes each captioned toctree group in the left sidebar fold under
its caption. ``True`` starts every group open, ``False`` every group folded, and a list of captions
(``["Get started"]``) starts those open. The group holding the current page always starts open.
The default, ``None``, leaves the groups unfolded, with plain captions.

Edit links: with Shibuya's ``source_*`` keys in ``html_context`` (``source_type = "github"``),
"Edit this page" opens the file in GitHub's editor. To link somewhere else, set
``source_edit_template`` in ``html_context``.
"""

import functools
import html
import json
import posixpath
import re
import subprocess
from importlib import metadata
from pathlib import Path
from typing import Any

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.config import Config
from sphinx.environment import BuildEnvironment
from sphinx.util import logging
from sphinx.util.osutil import relative_uri

from . import google_analytics, posthog

__version__ = "0.1.0"

HERE = Path(__file__).parent
logger = logging.getLogger(__name__)

# Open stand-ins for nominal.io's fonts: Geist for its Muoto (text) and Geist Mono for its Fraktion Mono
# (labels: tabs, captions, buttons); JetBrains Mono, the design system's code font
# (https://design.nominal.io/DESIGN.md), stays for code.
FONTS = "https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&family=JetBrains+Mono:wght@400;500;700&display=swap"

# the rendered sidebar: one block per captioned toctree group, and the links in it
_CAPTION = re.compile(r'(?=<p class="caption")')
_HREF = re.compile(r'href="([^"#]*)')
# a group's caption, and an entry marked as the current page (or one of its ancestors)
_CAPTION_TEXT = re.compile(r'(<p class="caption"[^>]*>)(.*?)(</p>)', re.DOTALL)
_CURRENT = re.compile(r'class="[^"]*\bcurrent\b')
_TAG = re.compile(r"<[^>]+>")

# API field lists whose entries are "name (type) -- description", and that separator, before or
# after smart quotes turn it into an en dash
_PARAM_FIELDS = {"parameters", "keyword arguments", "other parameters"}
_PARAM_SEPARATOR = re.compile(r" (?:--|–) ")


def theme_options(
    *, github_url: str | None = None, github_tab: bool = True, **overrides: Any
) -> dict[str, Any]:
    """Shibuya options for a Nominal docs site; keyword arguments override the defaults.

    With ``github_url`` and tabs (``nav_links``), a GitHub tab to the repo ends the tabs, unless
    ``github_tab=False`` or a tab already links there.
    """
    options: dict[str, Any] = {
        "accent_color": "gray",
        # follows the visitor's system setting, unless they pick light or dark with the theme switch
        "color_mode": "auto",
        "x_url": "https://x.com/nominal_io",
        "linkedin_url": "https://www.linkedin.com/company/nominal-inc/",
        # header icons before the buttons; a project lists its own (Shibuya's nav_socials format)
        "nav_socials": [],
        "toctree_titles_only": True,
    }
    if github_url:
        options["github_url"] = github_url
    options.update(overrides)
    links = options.get("nav_links")
    if github_url and github_tab and links:
        if not any(_same_url(link.get("url"), github_url) for link in links):
            options["nav_links"] = [*links, {"title": "GitHub", "url": github_url}]
    return options


# Nominal's docs sites with an intersphinx inventory, by the name each takes in intersphinx_mapping
DOCS_SITES = {
    "nominal": "https://nominal-io.github.io/nominal-client",
    "instro": "https://instro.nominal.io",
    "panominal": "https://nominal-io.github.io/panominal",
}


def intersphinx(*names: str) -> dict[str, tuple[str, None]]:
    """``intersphinx_mapping`` entries for Nominal's docs sites, by name (see ``DOCS_SITES``).

    ``intersphinx_mapping = {**intersphinx("nominal", "instro"), "python": (...)}`` links references
    and, through sphinx-codeautolink, the names in code blocks to those sites' API docs.
    """
    unknown = sorted(set(names) - DOCS_SITES.keys())
    if unknown:
        raise ValueError(f"no Nominal docs site named {', '.join(unknown)}; known: {', '.join(DOCS_SITES)}")
    return {name: (DOCS_SITES[name], None) for name in names}


def _same_url(a: str | None, b: str) -> bool:
    return bool(a) and a.rstrip("/").lower() == b.rstrip("/").lower()


@functools.cache
def theme_commit() -> str | None:
    """The theme's git commit: the one a git install recorded, or a local checkout's HEAD."""
    try:
        direct_url = metadata.distribution("nominal-sphinx-theme").read_text("direct_url.json")
        commit = json.loads(direct_url or "{}").get("vcs_info", {}).get("commit_id")
    except (metadata.PackageNotFoundError, json.JSONDecodeError):
        commit = None
    if commit:
        return commit
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip() or None


# settings every repo using the theme had in its conf.py; each applies only when the project doesn't
# set it, and the MyST ones only with MyST
DEFAULTS: dict[str, Any] = {
    "html_copy_source": False,
    "myst_enable_extensions": ["colon_fence", "deflist", "attrs_inline", "attrs_block", "fieldlist"],
    # a plain ```mermaid fence is a diagram, as on GitHub and in JupyterLab
    "myst_fence_as_directive": ["mermaid"],
    "myst_heading_anchors": 6,
    "myst_links_external_new_tab": True,
    # each diagram as tall as its content, not sphinxcontrib-mermaid's fixed 500px
    "mermaid_height": "auto",
    # dev.nominal.io serves this version itself (scripts/shared.py in nominal-io/dev.nominal.io pins
    # the same), so change both together. It includes the ELK layout: no mermaid_include_elk.
    "mermaid_version": "12.4.1",
    # a page's code blocks run in order, like a notebook's cells, so a name imported in one block
    # links in the blocks after it
    "codeautolink_concat_default": True,
    # a Python block that doesn't parse, such as a signature with types (`name: str = ...`), stays
    # unlinked instead of warning; sphinx-codeautolink's other warnings are off by default
    "suppress_warnings": ["codeautolink.parse_block"],
}


# How Mermaid draws, as before Mermaid 12 changed each default: its classic look rather than "neo",
# dagre unless a diagram asks for another layout (front matter `layout: elk`), and labels wrapped at
# 200px rather than 120px. A project's own mermaid_init_config wins, setting by setting.
MERMAID_INIT: dict[str, Any] = {"look": "classic", "layout": "dagre", "flowchart": {"wrappingWidth": 200}}


def _set_defaults(config: Config) -> None:
    # _raw_config holds what conf.py set, and _overrides what -D set; Sphinx keeps no other record
    # of a setting's source. MyST reads its settings at builder-inited, after this.
    for name, value in DEFAULTS.items():
        if name == "myst_fence_as_directive" and not config.nominal_mermaid:
            continue  # without Mermaid, a ```mermaid fence stays a code block for the project to draw
        if name in config and name not in config._raw_config and name not in config._overrides:
            setattr(config, name, list(value) if isinstance(value, list) else value)
    if "mermaid_init_config" in config:
        own = dict(config.mermaid_init_config or {})
        config.mermaid_init_config = {
            **MERMAID_INIT,
            **own,
            "flowchart": {**MERMAID_INIT["flowchart"], **own.get("flowchart", {})},
        }
    if "html_title" not in config._raw_config and "html_title" not in config._overrides:
        config.html_title = config.project


def _on_config_inited(app: Sphinx, config: Config) -> None:
    _set_defaults(config)
    # appended, so a project's own _static and _templates win over the theme's
    config.html_static_path.append(str(HERE / "static"))
    config.templates_path.append(str(HERE / "templates"))
    if not config.html_favicon:
        config.html_favicon = str(HERE / "static" / "favicon.svg")
    ctx = config.html_context
    if ctx.get("source_type") == "github" and ctx.get("source_user") and ctx.get("source_repo"):
        # Shibuya's defaults; its own link opens the file view, not the editor
        version = ctx.get("source_version", "main")
        path = ctx.get("source_docs_path", "/docs/")
        ctx.setdefault(
            "source_edit_template",
            f"https://github.com/{ctx['source_user']}/{ctx['source_repo']}/edit/{version}{path}{{}}",
        )


def _tabs(app: Sphinx) -> dict[str, str]:
    """Each internal nav_links tab's folder ("" for the tab without one) -> its url."""
    tabs: dict[str, str] = {}
    for link in app.config.html_theme_options.get("nav_links") or []:
        url = link.get("url") or ""
        if url and not re.match(r"[a-z]+:", url) and not link.get("children"):
            folder = posixpath.dirname(url)
            tabs.setdefault(folder + "/" if folder else "", url)
    return tabs


def _section(path: str, folders: list[str]) -> str:
    return max((f for f in folders if f and path.startswith(f)), key=len, default="")


def _on_page(
    app: Sphinx, pagename: str, templatename: str, context: dict[str, Any], doctree: Any
) -> None:
    target = app.builder.get_target_uri(pagename)
    # the docs hub's home page, nominal_hub_depth folders above this project's home (one, from
    # /{project}/)
    context["nominal_hub_url"] = app.config.nominal_hub_url or (
        relative_uri(target, "") + "../" * app.config.nominal_hub_depth or "./"
    )
    context["nominal_docs_url"] = app.config.nominal_docs_url
    context["nominal_header_project"] = app.config.nominal_header_project
    context["nominal_header_search"] = app.config.nominal_header_search
    context["nominal_header_buttons"] = app.config.nominal_header_buttons
    # stamped in the footer (partials/site-foot.html)
    context["nominal_theme_commit"] = theme_commit()

    tabs = _tabs(app)
    current = _section(pagename, list(tabs))
    context["nominal_tab"] = tabs.get(current)
    toctree = context.get("toctree")
    sectioned = app.config.nominal_section_sidebar and len(tabs) >= 2
    open_groups = app.config.nominal_sidebar_open
    if toctree is None or not (sectioned or open_groups is not None):
        return
    # where this page's relative links start: its folder (dirhtml pages are folders themselves)
    page_dir = target if target.endswith("/") else posixpath.dirname(target) + "/"
    if page_dir == "/":
        page_dir = ""

    def sidebar_toctree(**kwargs: Any) -> str:
        kept = []
        for block in _CAPTION.split(toctree(**kwargs)):
            if sectioned:
                href = _HREF.search(block)
                if not href:
                    continue
                linked = posixpath.normpath(
                    posixpath.join(page_dir, href.group(1) or ".")
                )
                if _section(linked + "/", list(tabs)) != current:
                    continue
            kept.append(block if open_groups is None else _fold(block, open_groups))
        return "".join(kept)

    context["toctree"] = sidebar_toctree


def _caption_name(caption_html: str) -> str:
    return html.unescape(_TAG.sub("", caption_html)).strip()


def _fold(block: str, open_groups: bool | list[str]) -> str:
    """A sidebar group whose caption is a button that folds it (nominal.js), open or folded to start."""
    caption = _CAPTION_TEXT.match(block)
    if not caption:
        return block
    start, inner, end = caption.groups()
    group = block[caption.end() :]
    is_open = (
        open_groups is True
        or (isinstance(open_groups, list) and _caption_name(inner) in open_groups)
        or bool(_CURRENT.search(group))
    )
    if not is_open:
        group = group.replace("<ul", "<ul hidden", 1)
    button = (
        f'<button type="button" class="nominal-fold" aria-expanded="{str(is_open).lower()}">'
        f'{inner}<i class="i-lucide chevron-right"></i></button>'
    )
    return start + button + end + group


def _check_open_groups(app: Sphinx, env: BuildEnvironment) -> None:
    # a renamed caption would otherwise leave its group folded without a word
    open_groups = app.config.nominal_sidebar_open
    if not isinstance(open_groups, list):
        return
    captions = {
        node.get("caption")
        for node in env.get_doctree(app.config.root_doc).findall(addnodes.toctree)
    }
    for name in open_groups:
        if name not in captions:
            logger.warning(
                "nominal_sidebar_open: no toctree caption %r in %s",
                name,
                app.config.root_doc,
            )


def _on_builder_inited(app: Sphinx) -> None:
    ga_id = app.config.nominal_ga_id
    if ga_id:
        app.add_js_file(google_analytics.src(ga_id), loading_method="async")
        app.add_js_file(None, body=google_analytics.script(ga_id))
    posthog_token = app.config.nominal_posthog_token
    if posthog_token:
        app.add_js_file(None, body=posthog.script(posthog_token))


def _split_param(para: nodes.paragraph) -> None:
    """Split "name (type) -- description" into a head paragraph and a description paragraph after it."""
    for index, child in enumerate(para.children):
        if not isinstance(child, nodes.Text):
            continue
        match = _PARAM_SEPARATOR.search(child)
        if not match:
            continue
        before, after = str(child)[: match.start()], str(child)[match.end() :]
        desc = nodes.paragraph(classes=["nominal-param-desc"])
        if after:
            desc += nodes.Text(after)
        desc.extend(para.children[index + 1 :])
        del para.children[index:]
        if before:
            para += nodes.Text(before)
        para["classes"].append("nominal-param-head")
        para.parent.insert(para.parent.index(para) + 1, desc)
        return


def _split_params(app: Sphinx, doctree: nodes.document) -> None:
    # each parameter's name and type on a line of its own, its description below (nominal.css)
    for field in list(doctree.findall(nodes.field)):
        if field[0].astext().strip().rstrip(":").lower() not in _PARAM_FIELDS:
            continue
        body = field[1]
        if body.children and isinstance(body[0], nodes.bullet_list):
            body[0]["classes"].append("nominal-params")
            heads = [
                item[0]
                for item in body[0].children
                if item.children and isinstance(item[0], nodes.paragraph)
            ]
        else:
            heads = (
                [body[0]]
                if body.children and isinstance(body[0], nodes.paragraph)
                else []
            )
        for para in heads:
            _split_param(para)


def _set_highlighting(app: Sphinx) -> None:
    # Shibuya's highlighter writes a light and a dark style; swap in ours, unless the project picked
    # its own pygments_style (Shibuya then uses that one alone)
    highlighter = getattr(app.builder, "highlighter", None)
    if app.config.pygments_style is not None or not hasattr(
        highlighter, "dark_style_name"
    ):
        return
    new = type(highlighter)("html", app.config.nominal_pygments_style)
    new.dark_style_name = app.config.nominal_pygments_dark_style
    app.builder.highlighter = new


def setup(app: Sphinx) -> dict[str, Any]:
    # dev.nominal.io's GA4 measurement ID (google_analytics.py); None: no analytics
    app.add_config_value(
        "nominal_ga_id", google_analytics.ID, "html", types=[str, type(None)]
    )
    # nominal.io's PostHog project token (posthog.py); None: no PostHog
    app.add_config_value(
        "nominal_posthog_token", posthog.TOKEN, "html", types=[str, type(None)]
    )
    # code highlighting in light and dark mode: Pygments style names, or dotted paths to style classes
    # (default: Atom's One Light and One Dark, in pygments_styles.py)
    styles = "nominal_sphinx_theme.pygments_styles"
    app.add_config_value(
        "nominal_pygments_style", f"{styles}.OneLightStyle", "html", types=[str]
    )
    app.add_config_value(
        "nominal_pygments_dark_style", f"{styles}.OneDarkStyle", "html", types=[str]
    )
    # the docs hub's home page, where DOCS in the header's logo leads; None: the hub's home page,
    # relative to the project
    app.add_config_value("nominal_hub_url", None, "html", types=[str, type(None)])
    # how many folders the hub's home page is above the project's home, when nominal_hub_url is None:
    # 1 for a project at /{project}/, 0 for the hub's own home page
    app.add_config_value("nominal_hub_depth", 1, "html", types=[int])
    # the header: the project's logo or name after the Nominal logo, the search, and which buttons
    # it shows (named in templates/partials/nav-socials.html)
    app.add_config_value("nominal_header_project", True, "html", types=[bool])
    app.add_config_value("nominal_header_search", True, "html", types=[bool])
    app.add_config_value(
        "nominal_header_buttons", ["product-guides", "request-demo", "open-app"], "html", types=[list]
    )
    # Nominal's docs, where DOCS in the header's logo leads, in a new tab
    app.add_config_value(
        "nominal_docs_url", "https://dev.nominal.io/", "html", types=[str]
    )
    # show only the current tab's toctree groups in the left sidebar
    app.add_config_value("nominal_section_sidebar", True, "html", types=[bool])
    # fold the left sidebar's toctree groups: True/False start them all open/folded, a list of
    # captions starts those open; None (the default) doesn't fold them
    app.add_config_value(
        "nominal_sidebar_open", None, "html", types=[type(None), bool, list]
    )
    # the {nominal-snippet} directive: fragments shared by every project using the theme
    app.setup_extension("nominal_sphinx_theme.snippet_directive")
    # stand-ins for the UUIDs in executed notebook outputs (output_ids.py)
    app.setup_extension("nominal_sphinx_theme.output_ids")
    # Mermaid diagrams, with Mermaid's own front matter (mermaid_frontmatter.py), unless conf.py sets
    # nominal_mermaid = False, for a project that draws its diagrams itself. Extensions load before
    # Sphinx applies conf.py's values, so this reads conf.py's own.
    app.add_config_value("nominal_mermaid", True, "env", types=[bool])
    if app.config._raw_config.get("nominal_mermaid", True):
        app.setup_extension("sphinxcontrib.mermaid")
        app.setup_extension("nominal_sphinx_theme.mermaid_frontmatter")
    # names in code blocks link to their API docs, the project's own or, through intersphinx, other
    # sites' (see intersphinx())
    app.setup_extension("sphinx.ext.intersphinx")
    app.setup_extension("sphinx_codeautolink")
    app.connect("config-inited", _on_config_inited)
    app.connect("builder-inited", _on_builder_inited)
    # after Shibuya's builder-inited, which sets up its highlighter
    app.connect("builder-inited", _set_highlighting, priority=900)
    app.connect("doctree-read", _split_params)
    app.connect("html-page-context", _on_page)
    app.connect("env-check-consistency", _check_open_groups)
    app.add_css_file(FONTS)
    app.add_css_file("nominal.css")
    app.add_css_file("nominal-path.css")
    app.add_js_file("nominal.js")
    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
