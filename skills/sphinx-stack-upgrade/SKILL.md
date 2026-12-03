---
name: sphinx-stack-upgrade
description: >
  Upgrade a documentation project from one Sphinx Stack release to another without losing project customisations.
  Builds a keep-list by diffing the project against the stack version it was on, merges conf.py by key,
  audits every removed extension against real docs usage, and finishes with a verification checklist.
  WHEN: upgrade sphinx stack, update sphinx stack, new sphinx stack version, sphinx-stack release,
  starter pack update, migrate to Ulwazi, switch from canonical-sphinx to Ulwazi, update_sp.py,
  merge conf.py with stack, sphinx stack breaking changes, docs _dev directory update.
license: Apache-2.0
metadata:
  author: Canonical
  version: "0.1.0"
  summary: Upgrade a project to a new Sphinx Stack release. Keep-list first, merge by key, audit removals, verify.
  tags:
    - documentation
    - sphinx
    - upgrade
---

# Upgrade a project to a new Sphinx Stack release

The official guides (linked below) are deliberately not prescriptive. They say "merge your customisations" without
saying how to find them or what to keep. This skill supplies that. Read the guide for the target version as well.

## Principles

- **Project-owned values win over stack defaults.** A stack value marked "TODO: fill in" is a placeholder. If the
  project already has a value, keep it. Exception: the key was renamed or removed, so migrate or drop it.
- **A diff against the new stack cannot find customisations.** It shows them as things to remove. Diff the project
  against the stack version it was on. Anything in the project that is not in the old stack is a customisation.
- **The old stack is a baseline, not proof of adoption.** A project may carry a stack version number and never have
  adopted everything that version recommends. Things the old stack ships that the project lacks are not
  customisations. Tell the user, and ask whether to follow the stack or keep the project's way.
- **Follow new key semantics, not the old rendered output.** If a key changed meaning, the value follows the new
  meaning and the visible result changes.
- **Remove only after auditing.** For everything the stack dropped, check that the project does not use it.
- **A kept value is not necessarily a working value.** Check that the new theme reads each project-added key.
- **Do not take cosmetic or scope-expanding changes.** Wordlist tidying, bot suggestions that widen scope and
  loosened lint configs are not part of the upgrade.
- **Project data is kept, not questioned.** Lists a project grows over time are project data: the `linkcheck_ignore`
  and `linkcheck_anchors_ignore_for_url` lists, the custom wordlist (`.custom_wordlist.txt`), `redirects.txt` and the
  project's own `intersphinx_mapping` entries. Keep them whole. They need no question, no "why" lookup and no entry in
  the customisation record, because the file is the record and its comments hold the reasons. Every project has
  them, so listing them tells the user nothing. The exceptions are a stack placeholder entry that nothing uses (for
  example an `ACME` example URL) and new default entries the target stack adds (see "Ask the user").
- **Ask, do not assume, on per-project choices** (see "Ask the user").

## Workflow

### 1. Establish the versions and the guide

1. Locate a local clone of `canonical/sphinx-stack` with all tags. If the user already has one, use it and do not
   edit it. Otherwise clone it: `git clone https://github.com/canonical/sphinx-stack /tmp/sphinx-stack`.
2. Find the stack version the project is really on. Read `<docs>/_dev/version` (before 2.0 the directory was
   `.sphinx/`, so look for `<docs>/.sphinx/version`), then confirm it with
   `python3 <skill dir>/scripts/conf_keys.py --closest <stack clone> <project conf.py>`, which ranks every tag by how
   closely its `conf.py` matches. The version file can be wrong: at tag 3.0 it still reads 2.0. If the two disagree,
   or no version file exists, use the closest tag as `<old>` and tell the user. The score only ranks, so confirm the
   choice by diffing the project's `Makefile` against that tag. `pre-extension` is the oldest layout.
3. Ask the user which release to upgrade to. Offer the latest tagged release as the recommended default
   (`git -C <stack clone> tag --sort=-v:refname`; never `main`) and list the releases between the project's version
   and each choice, so the user sees how many hops each option crosses. Then check the chosen tag out as a separate
   worktree, so the clone (and this skill, if it lives there) stays where it is:
   `git -C <stack clone> worktree add /tmp/sphinx-stack-<target> <target>`.
4. Choose the guide. If `canonical_sphinx` is not in `extensions` in `conf.py`, the project is not on an
   extension-based stack: use the legacy guide. Otherwise use the new-stack guide. Both are linked from the target
   version's release notes.
5. Record a baseline: does the project build now, with how many warnings? Do not start from a red build.
6. Plan the hops. List every tagged release from `<old>` to the target (`git tag` in the stack clone). A project on
   1.x that targets 3.0 crosses 2.0 and 3.0: apply each release's breaking changes and dependency changes, in order,
   in one merge. Do not look only at the last hop. Tell the user the hops before you start.

### 2. Read what changed, then find what the project uses

1. Collect the sources for **every hop**, meaning each consecutive pair of tags from `<old>` to the target, not only
   the last one. For each version crossed:
   - Its release notes: `https://documentation.ubuntu.com/sphinx-stack/latest/release-notes/<version>/`. Pay attention
     to "Breaking changes", "Deprecated features" and "Dependency changes". If the page cannot be read, say so in the
     report and carry on from the other two sources.
   - Its section in `CHANGELOG.md` in the target worktree. The "Changed" list names the files touched.
   - The diff between the two tags, with no path filter, so root files are included:
     `git -C <stack clone> diff <a> <b> --stat -- . ':!skills'`, then `git diff <a> <b> -- <file>` for the files
     that matter: `docs/conf.py`, `docs/requirements.txt`, `docs/Makefile`, `.readthedocs.yaml`, `.gitignore`,
     `docs/_dev/` and `.github/workflows/`. The stack keeps files such as `.readthedocs.yaml` at its repository root,
     outside `docs/` and `.github/`. A filtered diff hides them.
2. Build the hop analysis on the fly. Nothing is stored in the skill for any version, so write it fresh for this
   project and put the results in the step 3 report. It is a table with one row per change and these columns: the
   change; its source (a release note line, or a file and line in the diff); what it removes or changes; the grep or
   command that finds its use in the project; and the result (used, unused, or not applicable). Include:
   - Every breaking change in the release notes.
   - Every file, extension, requirement, workflow, `Makefile` target and `conf.py` key the diff removes or renames,
     even if the notes do not mention it. Release notes alone are not enough: removals do not always appear in them.
   - Every dependency pin that changed.
   - Anything the notes mention that the diff does not show. Flag it as unverified.
   - Deprecations. Report them and do not act on them unless the user asks.

   For a removed extension, take its directive and role names from that extension's own documentation and grep the
   docs for them. For a removed config key, grep `conf.py`. For a removed file or script, grep the whole repository
   for its path. Also check these, because notes and diffs tend to miss them: `{{ ... }}` substitutions and a loader
   for a substitutions file in `conf.py` (a project that uses them keeps its loader and needs `pyyaml`), and extensions
   the old stack loaded implicitly (compare the old stack's `extensions` list with the project's and grep the docs
   for the directive, for example a fenced `mermaid` block).
3. Run every grep and command from the table, and fill in the result column. Report what the project **uses**. Do
   this once per hop. Do not rely on a remembered or stored list for a version: if a change is not in the sources
   above, it is not in the table.
4. Keep the table as the working record for the merge. Re-run any row whose result could change after a hop's edits.
5. Compare `conf.py` by key, not by position:
   `python3 <skill dir>/scripts/conf_keys.py <old conf.py> <project conf.py> <new conf.py>`
   (extract the old and new files with `git -C <stack clone> show <tag>:docs/conf.py`). Release notes alone are not
   enough: removals do not always appear in them. Read the five sets as follows:
   - PROJECT-ADDED and PROJECT-CHANGED are customisations, unless the project's value equals the new stack's value.
     Then the project adopted it early and it is not a customisation.
   - NOT-ADOPTED is something the old stack recommends that the project lacks. Ask about each (see "Ask the user").
     Optional community links such as `matrix` and `mattermost` show up here, and the answer is usually "keep it
     out".
   - NEW-IN-STACK and DROPPED-BY-STACK are the upgrade itself.
6. Do the same for the stack-owned files that are not `conf.py`: `Makefile`, `.readthedocs.yaml`, both `.gitignore`
   files, `_dev/*`, `requirements.txt` and the workflows the old stack ships. For each, run
   `git -C <stack clone> show <old>:<path> | diff - <project path>`. A line the old stack has and the project lacks is
   either a customisation or something the project never adopted. For example, `fail_on_warning: true` in
   `.readthedocs.yaml` was in the stack long before 3.0 and a project can lack it. Treat each such line as NOT-ADOPTED
   and ask.
7. Find out why each customisation exists. Never write a reason you did not find. Git shows what was set and when,
   not why: do not call a value deliberate or "on purpose" unless a commit message, a comment in the file or the user
   says so. Look in this order:
   1. The project's own record, if it has one (see step 6).
   2. Git history: `git log -S'<text>' --reverse --format='%h %ad %an %s' --date=short -- <file>`. The first line is the
      commit that introduced it; later lines only moved or reformatted it. Read the introducing commit's message and
      diff, and the pull request it names. Also check whether the item was once used and later stopped being (for
      example a key a template rendered until the template was replaced), because that history is part of the reason.
   3. Otherwise record the reason as "unknown" and ask the user.

### 3. Report before editing

Give the user:

1. The keep-list (PROJECT-ADDED and PROJECT-CHANGED keys, project-only files in `_dev/`, custom Makefile targets and
   workflows). Project data (see Principles) is named in one line and not itemised.
2. The reasons table: for each keep-list item other than project data, the file, the commit or pull request that
   introduced it, the reason found and where it came from, or "unknown".
3. The NOT-ADOPTED list: what the stack recommends and the project lacks, and the stack version it came from.
4. The grep results for removed features.

Then put every open decision to the user as its own question, in the format under "Ask the user". Every NOT-ADOPTED
item is a decision. Every "unknown" reason is a question too: ask why it was added, offering the commit message as
the likely answer. The report is not complete until the questions are asked: never end it with a "Questions" heading
and no questions. Re-read the project's working tree immediately before asking, because the user or another session
may already have changed it. Edit after the user has answered.

### 4. Merge

Build after each independent step. Changes that depend on each other land as one step. For example, a new
`conf.py` that loads a new theme fails to build without the matching `requirements.txt`.

1. `conf.py` and `requirements.txt` together. See `references/conf-py-merge.md`.
2. `Makefile`, `.readthedocs.yaml`. Take the stack's file, then re-apply the project's customisations by diffing
   against the old stack's file. Keep project hooks (for example a `$(FILES)` argument on a target).
3. `_dev/`. The guide says to replace it wholesale. **First list files in the project's `_dev/` that the old stack
   did not ship** (for example a project-owned script called from CI), and preserve them.
4. Set `_dev/version` to the target tag by hand. Do not copy the stack's file: at tag 3.0 it still reads `2.0`.
5. `.gitignore` in the repo root and the docs directory: drop entries the stack removed, add what it added.
   The custom wordlist: if the old stack shipped a word list of its own that the target stack removed (before 2.0 it
   was `.sphinx/.wordlist.txt`), do not copy it over. Run `make spelling` after the merge, and add to the project's
   `.custom_wordlist.txt` only the genuine terms Vale flags. Never loosen the spelling configuration.
6. Workflows. Keep the project's CI as close as it is; patch rather than replace unless the user chooses
   otherwise. When adopting a stack script, add or check the workflow that calls it: a script with no caller is inert.
   A workflow that checks out another repository at run time (the stack's `check-removed-urls.yml` checks out
   `canonical/sphinx-stack`) runs unpinned code from that repository's default branch. Flag it to the user and offer to
   call the project's own copy of the script instead. Check that the workflow runs the copy you adopted, not a remote
   checkout, so the copy in the project is not left unused.
7. Templates and static files. Delete only what the new theme replaces. Check each directory for project content
   first, then check for directories left empty and the settings that point at them (`html_static_path`).
8. Search the whole repository for consumers of removed paths, make targets and tools: scripts, bots, workflows,
   READMEs. Search by the removed toolchain's names as well as its paths: `aspell`, `pyspelling`, `markdownlint`,
   `npx`, `setup-node` and `node-version`, and any package a workflow installs for a tool the new stack no longer uses.
9. Keep a ledger as you work, so the final report is not reconstructed from memory:
   - **Removed:** each file, key, extension, requirement or workflow step you deleted, why, and what you checked
     first (for example "no `:none:` found in `docs/`").
   - **Deviations from the stack:** one row per item, never one row for a group. Each row has: the file and key, the
     project's value, the stack's value, why they differ, and the basis: *user decision*, *hard rule*,
     *project-owned value*, or *measured* (you saw a build or check fail without it). If you chose a value and cannot
     name the basis, you guessed: stop and ask the user instead. Include files the project keeps that the stack no
     longer has, stack files the project did not adopt, and any stack placeholder or TODO comment you left in place.
     Before you call a file project-owned, check that it is tracked and not generated: `git ls-files <path>` must list
     it and `git check-ignore -v <path>` must not.
   - **Files created, changed and deleted:** every path, with `git status --short` as the source. Mark the files you
     created (for example a record file or a copied stack script), and name untracked files that were already there so
     they are not mistaken for yours. Name only paths that exist.

### 5. Report

Report only checks you ran. Before the report, the only check you have run is `make html`, your own proof that each
merge step builds (step 4). Do not run `make spelling`, `make woke`, `make lint-md`, `make linkcheck` or `make pa11y`
yet: the user chooses those in step 6, and running them first takes the choice away. Give the user, in this order:

1. **Removed.** The ledger's removed list.
2. **Deviations from the stack.** The ledger's deviation list, one row per item, with the basis for each.
3. **Files.** The ledger's created, changed and deleted list, from `git status --short`.
4. **Open questions.** Every question that is still open.

### 6. Finish with questions

The report is not the end of the run. After it, ask these questions with the question tool, one question each, as the
last thing you do. Do not end your turn on the report. Do not turn them into sentences inside the report ("want me
to write a record?"): a sentence in a report is easy to miss and cannot be answered as a choice. For each, say what
each option does and what it costs, as described in "Question format". There are two fixed questions, below, and one
more per failing check after the checks have run. Ask the checks question first, then the failing-check questions,
and the record question last, so the record describes the final state of the project.

1. **Run the checks?** Options: all of them; a chosen subset (then ask which, with the question tool's multiple
   choice); none. The targets are `make spelling`, `make woke`, `make lint-md`, `make linkcheck`, and `make pa11y` if
   the project uses it. Say that `make linkcheck` needs network access and is the slowest. Run what is chosen, from
   `references/verification.md`, and report each target's result separately, including failures. Do not claim a target
   passed that you did not run, and do not loosen a configuration to make one pass. A check that fails is not a final
   result and is not a reason to edit anything unasked: for **each failing target**, ask one more question with the
   question tool before you touch any content. Leaving a check red is a valid answer, so never edit page content,
   the wordlist or an ignore list to make a check pass without being asked. Each question gives the number of findings
   and three example findings with file and line, which files a fix would change, and what the fix does to the
   rendered text. It also says whether the CI job for that target would go green, and how to undo the change. The
   options depend on the target:
   - `make spelling`: reword the flagged text; add the genuine terms to `.custom_wordlist.txt` (list them, and do not
     add a misspelling or a possessive of an ordinary word); or leave it failing.
   - `make woke`: reword each flagged term (give the replacement for each); or leave it failing.
   - `make lint-md`: insert the missing blank lines or fix the heading style by hand, and check the diff afterwards,
     since the tool's own auto-fix can corrupt lists and code fences; or leave it failing.
   - `make linkcheck`: add the URLs that an unauthenticated checker cannot reach, such as private repositories that
     answer 404, to `linkcheck_ignore` (list them); fix or remove the links that are really dead; or leave it
     failing. Say which of the failures are of each kind, and that a rate-limit (429) or timeout is not a dead link.
   - `make pa11y`: fix the flagged markup; or leave it failing.
2. **Write a customisation record?** Options: write it, tracked in git (recommended); write it, git-ignored (local
   only); do not write one. Recommend a file next to `conf.py` (for example `customisations.md`), tracked, and added
   to `exclude_patterns` so Sphinx does not build it. Tracked is the default because the record's job is to survive
   to the next upgrade, which may be on another machine, a fresh clone or another person's checkout, and a git-ignored
   file is lost in all three. If the user wants it local only, add it to `.gitignore` and tell them it will not reach
   others. If they choose to write it, write one entry for every customisation kept: the item, where it is, what it
   does, why it is there and who or what said so (user, commit, or pull request), and what to check at the next
   upgrade (for example "does the new stack's linkcheck support changed-files only?"). Also record every NOT-ADOPTED
   item the user chose to keep as the project's way, with their reason. Do not copy project data into it (the
   `linkcheck_ignore` list, the wordlist, redirects). Never write secrets or tokens into it. The record is project
   content, so the project's own checks apply to it: run `make spelling` and `make lint-md` after writing it, and fix
   the prose or add genuine terms to the project's wordlist. Never loosen a lint configuration for it. Because this
   edits `conf.py`, rebuild with `make html` afterwards and report the result. The next upgrade reads this file first
   (step 2.7).

## Ask the user

Do not decide these silently. Ask each decision as its own question, never grouped, so the user can answer each
differently. Where the environment has a structured question tool, use it with one question per decision.

### Question format

Every question has the same six lines, in this order, plus a seventh when the project owns the item. None may be left
out and none may be merged into another. The reader has not opened `conf.py` and may not know the setting, so name
the setting in plain words in the first line.

1. **What it is.** Two to four plain sentences: what the setting controls, where a reader or contributor sees it (a
   page, the header, a CI job, a build step), and what happens if it is wrong or missing. Define any tool or term the
   first time you use it (for example "Vale, the spelling and style checker", "Ulwazi, the docs theme"). If the stack
   does not have it, say what it does for the project.
2. **Where.** File and line in the project. If the setting is not in the project, write "not in your project".
3. **Your value.** The project's literal value before the upgrade, or "not set". Add the working-tree value only if it
   differs from that.
4. **Sphinx Stack (<old version>).** What the old stack has for this, in one of two forms, always starting with the
   words "Sphinx Stack": the literal value in quotes with its file and line, or "not in the Sphinx Stack".
5. **Sphinx Stack (<new version>).** The same for the target stack, in one of three forms: the literal value in quotes
   with its file and line in the target worktree, "removed in <new version>", or "not in the Sphinx Stack". This is
   what the upgrade is trying to change the setting to, so add a few words on why the stack changed it if the release
   notes or `CHANGELOG.md` say. Never describe a value instead of quoting it, and never invent one.

   Decide which form by checking **both** stack versions for the key, not by reading `scripts/conf_keys.py` alone.
   PROJECT-ADDED means the old stack lacks it, but the target stack may now have it. If neither stack has it, write
   both lines as: "Sphinx Stack (<version>): not in the Sphinx Stack. This is your own customisation." A question
   about a customisation must say this in plain words. Never leave the stack lines out because the stack has nothing
   to show.
6. **Divergence.** Exactly one of these labels. The first four are what `scripts/conf_keys.py` reports: *you added
   it* (PROJECT-ADDED), *you changed it from the stack default* (PROJECT-CHANGED), *new in the target*
   (NEW-IN-STACK) or *dropped in the target* (DROPPED-BY-STACK). The fifth is *not adopted from an earlier stack
   version* (NOT-ADOPTED, or a line the project lacks in a stack-owned file): name the version, for example "in the
   stack since 1.0.0". This tells the user whether the value was their own choice or a carried-over default, or
   whether the project never took something the stack recommends. For files and workflows, use the same idea in
   words: the project's own, changed from the stack's, new in the stack, or not adopted.
7. **Why it is there.** Only for items the project owns (*you added it*, *you changed it*) and for *not adopted*
   items, where it is why the project lacks it. Give the reason you found and its source: the project's record, or the
   commit or pull request. If you found none, write "unknown"
   and ask the user to say why. Never write a reason you did not find.

Then give the options. Each option is its own line and says three things: what a reader of the docs sees, what
changes for the build or CI, and how easy it is to undo. Say so when an option has a cost the user may not expect,
such as a check that stops running. Then give the recommendation and its reason, citing what you checked (a build
result, a commit, a stack file and line), not a general preference. Use the same labels in every question. Do not
switch between wordings such as "original", "before" and "current".

Put every line, the options and the recommendation inside the question text itself. A question tool may show only
that text, so context placed in a message before the call can be lost. Before asking, check each question has all
its lines and that lines 4 and 5 both start with "Sphinx Stack" and either quote a value or say "not in the Sphinx
Stack" or "removed". If you cannot fill a line, look it up in the stack worktree. A question with no Sphinx Stack
lines is invalid. Do not ask it.

Example:

> **Header project-name link**
> What it is: the project name at the top of every page is a link. Ulwazi (the docs theme) points it at the docs home
> page by default. If `product_page` is set, it points there instead, so a reader who clicks the name leaves the docs
> for that site. This changes every page's header and nothing else.
> Where: `docs/conf.py:59`, key `html_context["product_page"]`.
> Your value: `"example.org/product"`.
> Sphinx Stack (2.0, `docs/conf.py:58`): `"product_page": ""`, an empty placeholder.
> Sphinx Stack (3.0): removed in 3.0. Ulwazi only reads it as an optional override of the header link.
> Divergence: you changed it from the stack default, and 3.0 dropped the key.
> Options:
> - Leave it unset. Readers: the name links to the docs home. Build and CI: no change. Undo: add the key back.
> - Set it. Readers: the name links to the product site and there is no link back to the docs home from the header.
>   Build and CI: no change. Undo: delete the key.
> Recommend: leave it unset, unless readers should land on the product site when they click the name. The Ulwazi
> configuration reference says setting it replaces the link to the docs root, so it is a swap, not an addition.

A customisation the stack does not have:

> **Support chat link in the header**
> What it is: a link to the project's chat channel, meant for the header's Resources menu. Readers would see it as a
> menu entry if the theme drew it. Whether it appears depends on the theme reading this key.
> Where: `<docs>/conf.py:77`, key `html_context["support_chat"]`.
> Your value: `"https://chat.example.org/channel"`.
> Sphinx Stack (2.0): not in the Sphinx Stack. This is your own customisation.
> Sphinx Stack (3.0): not in the Sphinx Stack. This is your own customisation. The theme reads only `matrix`,
> `mattermost` and `discourse` in the header, so this key is never shown.
> Divergence: you added it.
> Why it is there: unknown. No record or commit explains it. Is it still needed?
> Options:
> - Drop it. Readers: no change, because nothing displays it today. Build and CI: none. Undo: add the key back.
> - Keep it with a comment that the theme ignores it. Readers: no change. It stays as a note for a future theme.
> - Move it to a supported key such as `matrix`. Readers: a chat link appears in the Resources menu, pointing at this
>   URL. Undo: remove the key. Only choose this if the URL is for that kind of chat.
> Recommend: drop it. I grepped the installed theme for the key and found no reader, so it renders nowhere.

A *not adopted* example:

> **Read the Docs: fail the build on warnings**
> What it is: a Read the Docs setting that makes the hosted build fail if Sphinx reports any warning, such as a broken
> reference. A failed build is not published, so a broken page cannot go live. Without it, Read the Docs publishes
> the page with the warning and says nothing.
> Where: `<docs>/.readthedocs.yaml:29-31`. The `sphinx:` block has no such key.
> Your value: not set.
> Sphinx Stack (2.0, `.readthedocs.yaml:30`): `fail_on_warning: true`.
> Sphinx Stack (3.0, `.readthedocs.yaml:30`): `fail_on_warning: true`, unchanged.
> Divergence: not adopted from an earlier stack version (in the stack since 1.0.0).
> Why it is missing: unknown. No record or commit explains it. Was it deliberate?
> Options:
> - Adopt it. Readers: no change today. Build and CI: a Read the Docs build with any warning now fails, so a warning
>   that slipped through locally blocks publishing. `make html` already fails on warnings, so the two will agree. Undo:
>   delete the line.
> - Keep it out. Readers and CI: no change. A warning can reach the published site unnoticed.
> Recommend: adopt it. `make html` already uses `--fail-on-warning` and exits 0 here, so the hosted build would pass.

Skip a question whose answer cannot change anything. For example, the CI Python version only matters if the project
adopts the stack's workflow, so ask it after that decision, and only when the answer was yes.

### Decisions to ask about

Ask a decision only when step 2 found it in this project. A project that already follows the stack on a point gets no
question about it. Decide by diffing the project against the old stack, not by running down this list. Each bullet is
a separate question, and a bullet that names several settings is several questions.

- A removed extension that the docs **do** use: keep it (re-add it) or migrate the markup?
- `license`: never replace it with the stack's. Ask only if it is empty: is that deliberate?
- The project has its own docs CI workflow that differs from the stack's `automatic-doc-checks.yml`: adopt the stack's
  or keep the project's?
- Required status check names: ask only if the user adopts the stack's workflow and the project requires checks that
  the stack renamed.
- A `Makefile` target the project changed from the stack's (for example `linkcheck` with an extra argument, or a flag
  the stack has and the project dropped): keep the project's version or take the stack's? Ask once per difference.
  A target identical to the old stack's gets no question.
- The removed-URL check: ask only if the target stack ships `_dev/check_removed_urls.py` and the project has its own
  check or none. Adopt the stack's script and the workflow that calls it, keep the project's check, or neither?
  Adopting the script without a workflow leaves it inert.
- `product_page`: ask only if the project sets it. Keep the value, or leave it unset so the header links to the docs
  root?
- The CI Python version: ask only if the user adopts the stack's workflow.
- The PDF format: ask only if the target `.readthedocs.yaml` sets `formats` and the project's differs. Is it enabled,
  and if so has it been checked?
- Project data that has new default entries in the target stack (for example new `linkcheck_ignore` defaults): ask once
  per list whether to add them, and say what each entry does. An entry such as `https://github.com` stops every
  GitHub link from being checked, which changes what `make linkcheck` covers.
- Any project-added key the new theme does not read: drop it, or find another way to render it. Ask once per key.
- A stack dependency pin the project would hold back or loosen (for example pinning an older version to avoid
  warnings): ask only after you have found the cause and looked for a configuration setting or documented option that
  fixes it on the stack's pinned version. Offer both, say what each deviates from, and say which one you measured.
  Never present a pin as the only way out without checking.
- Each NOT-ADOPTED item: follow the stack's version, or keep the project's way. Ask once per item.
- Each customisation whose reason is "unknown": why was it added, and is it still needed?

## Hard rules

- Never overwrite `project` (append "documentation" if the theme guide says so), `author`, `license`,
  `ogp_site_url`, `slug`, `html_context` repository keys, redirects or `intersphinx_mapping` with the stack's values.
- Never loosen `_dev/` lint configuration to make a check pass. Fix the content.
- Never "fix" a path in prose without checking which repository the prose describes.
- Never apply a review-bot suggestion without checking it against the theme's reference.
- Every key must exist in the theme's configuration reference. Delete keys it lists as unsupported and rename
  deprecated aliases: a deprecation warning fails a build that uses `--fail-on-warning`.
- Never write a reason for a customisation that you did not find in the project's record, git history, a comment in the
  file or the user's answer. "Unknown" is a valid answer.

## Sources

- Update guide: https://documentation.ubuntu.com/sphinx-stack/latest/how-to/update-sphinx-stack/new-sphinx-stack/
- Legacy guide: https://documentation.ubuntu.com/sphinx-stack/latest/how-to/update-sphinx-stack/legacy-sphinx-stack/
- Release notes: `https://documentation.ubuntu.com/sphinx-stack/latest/release-notes/<version>/`
- Ulwazi setup: https://documentation.ubuntu.com/sphinx-stack/latest/how-to/configure-ulwazi/
- Ulwazi configuration reference: https://documentation.ubuntu.com/ulwazi/content/configuration/

## References

- `references/conf-py-merge.md`: keep, take and drop rules for `conf.py`, and Ulwazi key checks.
- `references/verification.md`: automated targets, the manual checklist, and how to test locally without fooling yourself.
- `references/worked-example.md`: customisations of two real projects, described generically, as a model for what a
  keep-list contains.
