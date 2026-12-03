# Merging `conf.py`

Rename the project's `conf.py` out of the way, put the stack's file in its place, and move the project's values in.
Always compare by key (`scripts/conf_keys.py`): the stack reorders and reflows the file, so a line diff is noise.

Examples of keys below are from the 2.0 to 3.0 jump and will differ for other hops: take the real list from the hop
analysis and `scripts/conf_keys.py`. The classification rules apply to any jump.

## Keep: project-owned values

- Identity: `project`, `author`, `ogp_site_url`, `slug`.
- `html_context` repository and community keys: `repo_folder`, `repo_branch`, `github_url`, `discourse`, `matrix`,
  `mattermost`.
- `html_context["license"]` and `copyright`. Taking the stack's license as an "update" replaces the project's own.
  A project may deliberately have **no** license (empty `name` and `url`): keep it empty.
- Redirects (`rerediraffe` settings and `redirects.txt`), `exclude_patterns` (keep project entries, for example a
  directory of generated content),
  `linkcheck_*`, `html_css_files` entries the project added, `rst_prolog`, `rst_epilog`.
- `intersphinx_mapping`: keep only the project's own entries. An entry that is the stack's example (for example
  `starter-pack`) and that nothing uses can go.
- Comments the project wrote. A comment that explains a project value (for example why `license` is empty) is
  project content: keep it above the value. Drop only the stack's placeholder text, such as "TODO: Specify your
  project's license", and say in the report if you leave any placeholder in place.
- Project code that the stack does not provide, such as a loader for `reuse/substitutions.yaml`. Keep its
  requirement (`pyyaml`) and its comment.
- Extensions the project added, with their requirements. If an extension was loaded implicitly by the old stack and
  the new stack drops it, keep it only when the docs use it, and leave a comment saying why.

Exception for all of the above: the key was renamed or removed in the new theme. Migrate it or drop it.

## Take: the new stack's value

- Values that were only the previous stack default and never chosen by the project (for example `ogp_image`). Check
  that the project's value equals the old stack's before replacing it.
- `html_theme`, new `extensions` entries, `llms_txt_*`, `set_modern_pdf_config`.
- Keys whose meaning changed (`html_title`), and renamed keys (`repo_default_branch` to `repo_branch`).

Carried-over defaults can pass review because they look like valid values. Decide each one on purpose.

## Drop: the theme provides it or the stack removed it

Check each key against the theme's own configuration reference. Delete keys it lists as unsupported, together with
their commented-out template blocks. Setting them has no effect.

Ulwazi 1.0 reference, snapshot. It is only a hint. The page is authoritative: re-read it for the theme version the
target stack uses, and ignore this list if the theme or its major version has changed:

- Not supported: `product_tag`, `github_issues`, `sequential_nav`, `display_contributors`, `path`.
- Deprecated aliases that warn: `github_version`, `github_folder`, `repo_default_branch`. A warning fails a build that
  uses `--fail-on-warning`.
- `product_page` must not be set unless the project wants the header's project-name link to go to its own site. When
  set, it replaces the link to the docs root.
- `feedback: True` needs `github_url`, or the feedback link is broken.
- Ulwazi defaults `repo_folder` to `/docs/` and does not inherit the old setting. A project whose docs live in
  another directory must set it, or edit/view links break silently.
- `default_source_extension` only matters for generated pages with no source file (`404`, `genindex`). Do not add it
  because a review bot suggested it.
- `myst_enable_extensions`: leave it unset unless needed. Setting it **replaces** Ulwazi's defaults (`substitution`,
  `deflist`, `linkify`).
- `ulwazi` must come before `sphinx_modern_pdf_style` in `extensions`.
- `project` should end in "documentation". `html_title = project`, and Ulwazi appends the suffix only when
  `html_title` is unset.

## Check that the theme reads every project-added key

A diff cannot tell you that a kept key still does anything. For each PROJECT-ADDED `html_context` key, search the
installed theme:

```bash
THEME=$(python3 -c "import ulwazi, pathlib; print(pathlib.Path(ulwazi.__file__).parent)")
grep -rn "<key>" "$THEME" --include='*.html' --include='*.py'
```

No hit, and the key is not in the reference, means it is ignored. Tell the user. Options are to drop it, to override
the relevant template (this forks the theme and needs a drift check), or to ask the theme maintainers.

## Reconcile `requirements.txt` with the result

Every extension in `extensions` needs its package in `requirements.txt`, and the reverse. Copy the stack's pins and
keep the project's extra requirements with their comments. `conf.py` and `requirements.txt` change together.
