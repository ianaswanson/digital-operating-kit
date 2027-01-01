# Digital Operating Kit

Instructions for AI assistants working in this repo. People should start with [README.md](README.md).

If `CLAUDE.local.md` exists, read it too. It holds the owner's private instructions and is never committed.

## What this is

A resource any group can use to decide how it will build, run, govern and staff digital products. It lists the capabilities a group needs and the decision each one asks for. The names to use: the **Digital Operating Kit** is the whole thing, the list is the "digital operating capabilities", the page that shows them is the "capability map", and what a group ends up with is its "digital operating model".

It never states any real team's actual setup. A team's answers are what the workshop produces, and they live with that team, not here.

## This repo is written for the public

Treat every commit, commit message, branch name, pull request and comment as something anyone can read, including drafts and work that is later removed.

- No employer, client, colleague or family names, no personal details, and no real group's answers.
- No secrets, private links or paths from someone's computer.
- Working notes go in `_working/`, which is never committed.
- Write in your own words. Link the source, and check its license allows the use. Do not copy text from a source.
- Turn on the check that runs before each push: `git config core.hooksPath .githooks`. It runs `scripts/check_private.py`, as does the build. It only catches known words, so read what you share.

## The source of truth

`items/C###.json`, one file per item, is the only thing to edit for item content. Read `docs/CHANGING.md` before any change. Structural changes (add, merge, split, retire, move, renumber, mark reviewed) go through `scripts/lifecycle.py`, never by hand. Field reference: the docstring in `lib/items.py`. Explainer fields: `explainers/SCHEMA.md`. Card fields: `docs/card-fields.md`. The story refers to items by permanent ID.

## Folder layout

```
items/        one JSON file per item: the source of truth
lib/          loads and saves items; reads a group's sheet
scripts/      the build, checks and tools; each file's docstring says what it does
explainers/   schema, checks and builder for the page about each item
map/          the map page, its looks and its behavior
journey/      the Larkway story; journey.py is written by hand
workshop/     the two-day workshop guide
roles/        the list of roles, their pictures and the page
traits/       group traits and presets; items say when they apply
conflicts/    pairs of capabilities whose answers can clash
model/        Larkway's made-up answers, for the sample model page
references/   how outside frameworks map to our items
theme/        shared colors, menu, credit line and night mode
tests/        tests for the decision check and the model page
docs/         how to change things, card fields, the settled story facts
```

`site/`, `data/` and `explainers/content/` are generated. Never edit them.

## Build and check

```
python3 scripts/build_all.py            # checks, generates and builds; stops at the first failure
python3 scripts/build_all.py --layout   # plus the browser layout check (needs playwright)
python3 scripts/check_item.py C240      # one item
python3 scripts/check_page.py C052      # screenshots of one page
```

After changing how a page looks, open it and look. The build cannot tell whether a page reads well.

## Content rules

- Plain language, active voice, short sentences, American spelling, no em dashes.
- Use product, service, part, portfolio, organization, group, team, user, customer and requester as `docs/TERMS.md` defines them. One piece of software is a product, not a service.
- Every key decision reads as the choice, the usual default and the tradeoff.
- Explain, do not recommend. Name vendors only as examples, beside alternatives.
- Check every product, version, date and legal duty against a current source before naming it.
- Laws are examples from more than one place, never one place's law as the rule.
- Examples are set at Larkway, or the City of Alder Falls for government-only items. Both are fictional. Settled facts are in `docs/LARKWAY.md`.
- The list is inclusive by design. Adding, merging, splitting or retiring an item is the owner's decision: propose it with the reason first.

## Git

Work on a branch and open a pull request. Merge once the build passes. Merging does not publish the site; that is a separate step the owner starts by hand.
