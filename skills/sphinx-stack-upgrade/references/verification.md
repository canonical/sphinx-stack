# Verification

## Automated

Run from the docs directory. The user chooses which of these to run (step 6 of the skill). Each one you run must pass;
do not loosen a configuration file to make one pass.

| Target             | Checks                                                                        |
| ------------------ | ----------------------------------------------------------------------------- |
| `make html`        | Build with `--fail-on-warning --keep-going`. A deprecation warning fails it. |
| `make run`         | The preview serves and renders.                                               |
| `make spelling`    | Vale spelling. Fix content or add real terms to the wordlist.                 |
| `make linkcheck`   | External and internal links.                                                  |
| `make woke`        | Inclusive language.                                                           |
| `make lint-md`     | Markdown style, for Markdown docs. Fix the content, not `_dev/.pymarkdown.json`. |
| `make pa11y`       | Accessibility, if the project uses it.                                        |

The Vale styles and `vale.ini` are fetched at run time from `canonical/documentation-style-guide` and are not
pinned. A new rule can fail a check with no change in the project. Fix the text the rule names.

### Running the targets as a batch

When the user chooses to run the checks, run them in this order from the docs directory and report each target's
exit status and its failure output on its own line:

1. `rm -rf _build && make html`. Delete `_build/` first so a removed page does not look present.
2. `make spelling`
3. `make woke`
4. `make lint-md`
5. `make linkcheck`. It needs network access and is the slowest. If the project passes `$(FILES)`, it checks only the
   pages listed in `FILES`. Say which scope you ran.
6. `make pa11y`, only if the project uses it. It installs from npm on first use.

Do not stop at the first failure: run the rest, so the user sees every failure at once. Leave `make run` out of the
batch. It is a server that never exits, and the manual checklist covers it. A target that could not run (no network,
missing `npm`) is reported as "not run" with the reason, never as passed. After fixing a failure, rerun the failed
target and `make html`, since a content fix can break the build.

## Manual

1. Serve the preview and look at it.
2. Check that the header links to external resources still work.
3. Review `conf.py` for real differences versus reorder-only differences, by key.
4. Confirm `license` was not overridden (or is still empty, if it was empty).
5. Check that nothing the stack newly added was missed.
6. Check that custom Makefile hooks survived (for example `$(FILES)` on `linkcheck`) and that `-q` is in the state
   the user chose.
7. Check `.gitignore` in the repository root and the docs directory.
8. Review `.readthedocs.yaml`. If `formats: pdf` is on, check the Read the Docs PDF build.
9. Check that the theme reads each project-added `html_context` key.
10. Build with the Makefile target, not a bare `sphinx-build`, and require exit 0 with no warnings.
11. Search the whole repository for consumers of removed paths and targets: `.sphinx/`, `markdownlint`, `aspell`,
    `make spelling`, in scripts, bots, workflows and READMEs.
12. Check that every adopted stack script is called by a workflow.
13. Check that project files that lived in `_dev/` are still there and still referenced.
14. If CI Python, required job names or the PDF format were open questions, list them as unresolved.

## Testing locally without fooling yourself

- Build from a copy that has a real git history (`git init` and one commit is enough). Without it the build warns
  `Error getting data from Git` for every directory, and `--fail-on-warning` fails it.
- Delete `_build/` before every rebuild. Sphinx does not remove output for deleted pages, so a removed page still
  looks present.
- To show that a change has no visible effect, build before and after and diff the HTML trees. Only `.buildinfo` and
  `sitemap.xml` should differ. With `-j auto` the sitemap order varies, so compare its sorted `<loc>` entries.
- Keep untracked drafts and notes out of the docs tree when building, or they add a "not included in any toctree"
  warning.
- With no browser available, check the built HTML and CSS: that the markup a rule targets exists, and which rule wins.
  Say in the report that it was not checked in a browser.
- Do not reuse a passing build from before the last edit. Rebuild after each change.
- Check that the virtual environment matches `requirements.txt`. The stack's `Makefile` builds the venv only when the
  directory is missing, so an existing venv keeps its old packages after you change a pin. A build in a stale venv
  can pass or fail for the wrong reason. Rebuild it, or build with a fresh one
  (`make html DOCS_VENVDIR=/tmp/<name>`), and say which you used.
