# Worked example: what a keep-list looks like

Two real projects were upgraded from the stack to 3.0. **Project A** is a monorepo whose docs live in a subdirectory
(it went from 2.0). **Project B** keeps the stack's layout (it went from 1.0.2). They show the kinds of customisation
to expect, not values to copy. Your project will differ: derive the keep-list from `scripts/conf_keys.py`, never from
this file.

For project A, running the script on `conf.py` at 2.0, the project and 3.0 reports (among others) these customisations:
a Slack entry in `html_context`, `html_theme_options['source_edit_link']`, an extra `intersphinx_mapping` entry,
`html_static_path`, `templates_path`, `myst_substitutions` (a loader in an `if` block), `rst_epilog`, and changed
`project`, `license`, `repo_folder`, `github_url`, `discourse`, `ogp_site_url` and `linkcheck_*`.

## Layout offset (project A only)

The docs live in a subdirectory of a monorepo; the stack assumes `docs/`. Adjust by hand: `.readthedocs.yaml`, the
workflows' `working-directory` and `paths:`, and `conf.py`. Keep `html_context["repo_folder"]` set to the real
subdirectory: Ulwazi defaults it to `/docs/`.

Project B keeps the stack layout, so none of this applies there. Check which case your project is before you assume.

## Values kept

| Item | Project | Why |
| --- | --- | --- |
| `project` | Own name, with the suffix the Ulwazi guide asks for. | The theme guide requires the suffix; the name itself is the project's. |
| `license` | A: its own. B: empty `name` and `url`. | An unguided agent replaced a project's license with the stack's. Empty is a deliberate choice for internal docs. |
| `substitutions` loader | A: kept, with `pyyaml`. B: dropped. | A's pages use `{{product}}`; none of B's pages use a substitution. The stub files left behind in B were dead and deleted. |
| An extension the old stack loaded implicitly | B: re-added, with a comment. | Pages use its fenced blocks with `myst_fence_as_directive`. The old stack loaded it without listing it. |
| A project extension | A: kept. | It is not part of the stack; see the colour setting below. |
| `intersphinx_mapping` | Project entries only. | B had only the stack's example entry, unused, so it was removed. |

## Values replaced

- A theme colour setting replaced a project CSS file that coloured separators in dark mode. The CSS file and its
  `html_css_files` entry were deleted. That left `_static/` empty (git drops it), so `html_static_path` was commented
  out as the stack does. The colour was checked in the built CSS, not in a browser.
- `repo_branch` replaced `repo_default_branch`. A review bot suggestion on `repo_folder` led someone to restore the old
  values by hand, which brought back the deprecated alias and failed `make html`. It surfaced only on a Makefile
  rebuild.
- `_templates/header.html` and `footer.html` were deleted, but `_templates/` also holds project content (page
  templates and others), so the directory stays. Only `templates_path` was dropped.

## Known gap: a kept key the theme ignores

Project A's `html_context["slack"]` was carried over and Ulwazi does not read it (a grep of the Ulwazi 1.0.3 package
finds no `slack`; only `mattermost`, `matrix`, `discourse` and `github_url` appear in `sections/header.html`). The old
header never rendered it either. Options that were built and checked: override `sections/header.html` (forks the theme
and needs a drift check), an undocumented top-level header link pair, the `help_links` panel, or an upstream request.
No option was chosen. This is the case for the "check that the theme reads each key" step.

## Build and CI customisations to preserve

- **A project-owned script inside `_dev/`** (A) is called by a workflow. The stack has no copy, so replacing `_dev/`
  wholesale deletes it.
- **A changed `Makefile` target** (A's `linkcheck`) passes `$(FILES)` so that pull requests check only changed pages,
  and omits `-q` because of the very large number of links. The stack's target has neither. B has no such change and
  keeps `-q`.
- **A custom docs-checks workflow** (A) computes changed files, calls the project's own linkcheck, and calls only the
  stack-side spelling and inclusive-language checks with a `working-directory` set. It deliberately does not adopt
  the stack's `automatic-doc-checks.yml`. B has no custom docs checks and adopted the stack's workflow whole.
- **The removed-URL check.** A adapted the logic into its own command, redirect-aware via its redirects file, called
  from its own workflow. B runs the stack's `_dev/check_removed_urls.py` from a workflow it added. Adopting the script
  without the workflow would have left it inert.
- **Consumers of removed tooling** (B): a doc-update bot ran `markdownlint-cli2` against the deleted
  `.sphinx/.markdownlint.json` and installed Node and `aspell` for the old tools. It was found only by searching the
  repository for removed paths.

## Mistakes seen with unguided agents

- Overrode almost every value back to the stack default, including the project name.
- Took the stack's license as an update.
- Treated paths in a page as stale and removed a paragraph. The page documented a different repository, so the paths
  were correct.
- Left the old `ogp_image`, `product_page` and the stack's Python 3.10 CI default in place without anyone choosing
  them.

## Decisions that were still open for the projects

Ask the user about each of these kinds of decision rather than assuming the example's answer: a kept key the theme
ignores; whether required status check names must change after the stack renamed its jobs; `product_page` (when it is
set to the project's own hosted URL, the header link goes there rather than to the docs root); the `project` suffix;
the CI Python version (the stack's workflow pins 3.10); and the Read the Docs PDF build (the stack enables it, and an
enabled PDF build must be checked).
