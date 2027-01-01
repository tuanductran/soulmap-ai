# Python Markdown package research notes

Observed during package research on 2026-08-18.

## markdown-it-py

Upstream: [markdown-it-py][1].

The repository README describes CommonMark baseline parsing, configurable syntax rules, a plugin model, token parsing via `MarkdownIt.parse`, HTML rendering, optional front matter/footnote plugins from `mdit-py-plugins`, security guidance, and active maintenance. The observed repository page showed 1.4k stars, 353 commits, and a latest commit dated Jul 8, 2026. The project is MIT-licensed.

The most relevant fit for SoulMap is not immediate rendering, but replacing regex-only Markdown structure inspection with a token stream for links, images, headings, fenced code, tables, front matter, and plugin syntax while retaining SoulMap-specific policy checks.

## Mistune

Upstream: [Mistune][2].

The repository README describes a fast Python Markdown parser with renderers and plugins. The observed repository page showed 3.1k stars, 843 commits, release v3.3.4 dated Jul 22, 2026, and BSD-3-Clause licensing. Mistune is a credible alternative for rendering or custom AST/plugin work, but markdown-it-py is the closer fit for CommonMark/GFM-compatible token-level linting and link/anchor analysis.

## Current implementation and dependency ownership

`markdown-it-py` is now a direct project dependency, locked at 4.4.0 in `uv.lock`. The runtime imports `MarkdownIt` from `src/soulmap/runtime/io/markdown.py` and uses the CommonMark token stream for code-block boundaries and Markdown link/image references. It is a parser, not SoulMap's HTML response renderer. Repository-specific policy (unsafe schemes, root boundaries, anchors, accessibility, and canonical wording) remains in SoulMap code.

Because the import is under `src/soulmap/runtime/`, the package belongs in `[project].dependencies`, not only in the development dependency group. The project now requires `markdown-it-py>=4.4.0` and locks 4.4.0. This floor is deliberate: upstream 4.3.0 fixed quadratic-time inline parsing and unterminated HTML handling; 4.4.0 fixed additional exponential/quadratic parsing paths when HTML is enabled, including the default `MarkdownIt()` and `commonmark` preset used by SoulMap. The runtime parser receives repository Markdown, so allowing older releases would retain avoidable denial-of-service exposure for crafted input. The upstream changelog is the compatibility and security source of truth [8].

## Historical initial gap assessment

The initial 2026-08 research described the pre-adoption state: no parser dependency and a deliberately small regex/subset parser in the maintainer tooling. That assessment is historical and must not be used to describe the current implementation.

## mdformat

Upstream: [mdformat][3].

The documentation describes mdformat 1.0.0 as an opinionated CommonMark-compliant formatter with a Python API, CLI, plugin API, and stable style choices. It intentionally does not support non-CommonMark engine syntax by default and may escape custom syntax to preserve rendering. It is therefore a possible future formatter, but not a drop-in replacement for SoulMap's current `pymarkdownlnt` contract without a migration comparison over the full knowledge base.

## mdit-py-plugins

Docs: [mdit-py-plugins][4].

The plugin collection provides front matter, GFM, autolinks, footnotes, definition lists, task lists, heading anchors, word count, containers, admonitions, math, subscript/superscript and MyST-related extensions. The front matter plugin parses an initial YAML block, while the GFM plugin can enable front matter and task lists. This is a strong companion to markdown-it-py if SoulMap adopts more parser-backed structural checks.

## python-frontmatter

Upstream: [python-frontmatter][5].

The package loads and parses YAML, JSON, TOML or other front matter with handlers. The observed repository page showed v1.3.0 released May 20, 2026, 185 commits, MIT license and migration to uv. It is a candidate only if SoulMap expands frontmatter beyond the current simple `name`/`description` key-value subset; otherwise adding it would be unnecessary dependency weight.

## Pydantic and jsonschema

Docs: [Pydantic validation][6].

Pydantic provides typed models, strict/lax validation modes, serialization and JSON Schema generation. It is a strong candidate for larger structured payloads or public Python APIs, but SoulMap's current CLI payload helpers are small, explicit, and security-conscious. Replacing them wholesale would add migration surface without an immediate Markdown-specific benefit.

Docs: [jsonschema][7].

`jsonschema` implements JSON Schema validation for Python, supports multiple drafts including Draft 2020-12, schema referencing, format validation and detailed validation errors. It is a better targeted candidate than Pydantic for validating generated Library catalogs/manifests or future eval datasets, provided a schema file and a real contract are added first. It should remain a dev/CI dependency unless runtime consumers need schema validation.

## References

[1]: https://github.com/executablebooks/markdown-it-py "markdown-it-py"
[2]: https://github.com/lepture/mistune "Mistune"
[3]: https://mdformat.readthedocs.io/en/stable/ "mdformat documentation"
[4]: https://mdit-py-plugins.readthedocs.io/en/latest/ "mdit-py-plugins documentation"
[5]: https://github.com/eyeseast/python-frontmatter "python-frontmatter"
[6]: https://pydantic.dev/docs/validation/latest/get-started/ "Pydantic validation documentation"
[7]: https://python-jsonschema.readthedocs.io/en/stable/ "jsonschema documentation"
[8]: https://github.com/executablebooks/markdown-it-py/blob/master/CHANGELOG.md "markdown-it-py changelog"
