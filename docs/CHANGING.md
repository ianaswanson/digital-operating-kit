# Changing the capability map

Everything about an item lives in one file, `items/C###.json`. The map, the explainer pages, the workshop lists, the Larkway journey and the sheet's reference columns are all built from those files. Change the file, run the build, open a pull request.

## The two numbers

| | Example | Changes? | Used for |
|---|---|---|---|
| Item ID | `C052` | Never. Not reused, even after retirement | File names, page links, the journey, the sheet's match key |
| Display number | `3.18` | Yes, when items move or are renumbered | What people see and say |

Link to pages by ID (`explain/C052.html`). Number links (`explain/3-18.html`) still work, as redirects.

## Common changes

| You want to | Do this |
|---|---|
| Fix a fact, a tool list or wording | Edit the item file. Then `python3 scripts/lifecycle.py reviewed 3.18` if you checked the whole item |
| Add an item | `python3 scripts/lifecycle.py add --area "Engineering" --name "Feature flags"`, fill in every `"TODO"`, add it to at least one journey step in `journey/journey.py` |
| Merge two items | `python3 scripts/lifecycle.py merge 3.9 --into 3.4 --reason "..."`. Reread the journey steps it names, and fold anything worth keeping into the target's card and explainer |
| Split an item | `python3 scripts/lifecycle.py split 9.2 --into "Name A" "Name B" --reason "..."`. Both start as copies; rewrite them, and move journey references that belong to the second |
| Retire an item | `python3 scripts/lifecycle.py retire 12.6 --reason "..."`. The build fails until its journey references are removed or reworded |
| Move an item to another area | `python3 scripts/lifecycle.py move 3.17 --area "Running the team"` |
| Change a component inside an item | Edit the item file; note it in `lifecycle.history` if it changes what the item means |

Nothing is ever deleted. Merged, split and retired items keep their file, so their old pages explain what happened and point to the replacement.

## Agnostic, not a setup

These are resources any group (everyone in an organization who builds and runs its digital products) uses to set itself up. They describe the capabilities a group needs and the decision each one asks for. They never state any real team's actual setup: a team's own answers are what the workshop produces, and they live with that team, not here. The item files name no organization, and vendors appear only as examples side by side with alternatives.

## Which groups an item applies to

Each item has `fit`: `applies_if` says which group traits it needs (empty means every group; `any` needs one of them, `all` needs every one), and `matters_more` lists traits that raise its priority. Groups are described by traits, not types, because types overlap: a government team doing internal work is Public sector plus Staff users plus Part of a larger organization. The six presets in `traits/traits.json` are common combinations. On the map, picking a group fades items that do not apply and outlines the ones that matter more. To add a trait, add it to `traits/traits.json`, then tag the items it affects; `scripts/check_items.py` rejects unknown traits.

- Keep vendor names out of the item files except as examples alongside alternatives. The build does not check this; the review does.

## Where an item sits

Each item has a `step`: its one place on the map. The map draws what an organization has to do as two loops with three rows below them. Making the product is one part of that. Marketing, money and hiring are other parts, so they do not go on the product's path.

Ask these in order and stop at the first yes:

1. **Is its main job to help people find, start using, get help with, or leave the product?** Use "The people you serve".
2. **Does it guide, staff or equip the whole organization, and would it still have to be true if no work moved for a month?** Use one of the nine groups.
3. **Otherwise it is part of making or running the product.** Use one of the eight steps.

### The people you serve

| Place | What it holds |
|---|---|
| Hear about it | How people learn the product exists: launch plans, the website, public announcements |
| Get started | What it takes to become a customer or user: prices, billing, the proof buyers ask for |
| Use it | Help for people using it: guides, feedback, the support desk |
| Stay or leave | Renewing, upgrading, canceling and taking their data with them |

News about one release or one outage stays on the path, with the work it reports on.

### The nine groups

| Row | Group | What it holds |
|---|---|---|
| What guides the work | Leadership | Who decides, why the group exists, and how its results are reported |
| | Money | Funding, and budgets and limits for the whole group |
| | Laws and policies | Legal duties, and rules the whole group follows |
| Who does the work | People | Roles, hiring, skills, growth and how the group works together |
| | AI agents | Which agents may work here, what they may reach or do, and the record of it |
| | Suppliers | Vendors, tools the group pays for, contracts and outside help |
| What the work uses | Hosting and systems | Accounts, hosting, network and shared setup that many products sit on |
| | Security | Who and what can get into the group's systems, and the proof of it |
| | Data and documents | What data the group holds, what it means, who owns it, who may see it and how long it is kept. Also where the group's documents live |

### The eight steps

Picture one piece of work moving from an idea to a live product. **At which step does this capability do its job?** Not when it is first set up, and not who does it.

| Step | What happens there |
|---|---|
| Choose | Decide what is worth doing, and in what order |
| Understand | Learn about the users, the problem and what success means |
| Design | Settle what the product will do and how it will work, look and read, before it is made |
| Build | Make it: the code, the pipelines and the working habits of the people and agents making it |
| Check | Prove it works and is safe before people get it |
| Release | Put it in front of people, or switch them over to it |
| Run | Keep the live product working, affordable and safe |
| Learn | See what happened, then improve it or retire it |

Stop at the first that answers:

1. **Is it about the live product, day to day?** Watching it, fixing it, restoring it, paying for it, or a target it has to meet once live: Run.
2. **Can it stop a change or a launch with a pass or a fail?** Check, even when it runs automatically on every change. A review of a plan before building is Design. People reviewing each other's code is a working habit: Build.
3. **Is it a rule or a setup used mainly at one step?** Put it where it is used, not where it was written. Coding standards: Build. A design system: Design. A place to store finished builds: Release.
4. **Is it a part of the product, such as search or an AI safeguard?** Put it where the choice is settled: Design.
5. **Is it a last approval or notice that goes out with a launch?** Release.
6. **Is it a routine that decides what to do next?** Choose. **A routine that looks back?** Learn.

The whole-organization view shows this loop as four boxes: Choose (with Understand), Build (with Design, Check and Release), Run and Learn.

### Places people get stuck

- **Leadership or Choose.** Who decides, and why the group exists, is Leadership. Which work comes next is Choose.
- **Data pipelines** are treated like any other product. Making them is Build and keeping them going is Run. Only rules about the data itself are Data and documents.
- **Cost.** What one live product costs is Run. Budgets and limits for the whole group are Money.
- **AI.** How agents work on code is Build. What agents may reach or do, and who they sign in as, is AI agents. AI inside the product is a part of the product, so it follows the eight steps.

Some items could sit in two places. Pick one: the map shows each item once.

The names and short descriptions are in `lib/items.py`: `STEPS`, `LOOP`, `SERVE` and `ROWS`. In the path view the map can also label the steps in the words of DevOps, SDLC, product development or the Double Diamond. Those labels are in `WORDS` in `map/build.py`.

## Risk levels

`risk` says what happens if the capability is missing, and how bad that is. The rule was set on 29 December 2026.

- **High**: without it, one ordinary mistake, attack or absence could directly cause serious harm that is hard to undo:
  1. Private data is exposed, or someone gets in who shouldn't.
  2. A law is broken, or people are shut out, charged wrongly or treated unfairly.
  3. Data, access or control is lost for good, or a product people rely on is down for a day or more.
  4. A harmful change, by a person or an AI, reaches users with nothing to catch it.
- **Medium**: it costs real time, money or trust, but the group can recover. Months of wasted work is Medium.
- **Low**: work is slower or messier, and few people outside the team would notice.

Two tests:

- **Direct.** The harm follows from this gap itself, not from a long chain of other failures.
- **Only for groups that need it.** Rate it for the groups it applies to. Being urgent, or having other capabilities build on it, does not raise the risk.

The risk text must show the harm that earns the level. Changing a level can move the item in or out of the workshop, and a High item needs proof at least every 3 months.

## Importance

`importance` answers one question: if a group cannot put everything in place, what comes first? Take the levels in order and stop at the first that fits.

1. **Essential**: needed before the first launch, and a lot rests on it. Leave it undone and many other capabilities cannot be decided or done properly. It is what the others stand on, not one serious safeguard among several. Keep it to about 25 to 30.
2. **Important**: a gap could directly cause serious harm that is hard to undo, as High is described in "Risk levels".
3. **Useful**: a gap costs real time, money or trust, but the group can recover.
4. **Extra**: without it, work is slower or messier, and few people outside the team would notice.

How many items name it in Builds on is a hint, not the answer: those links are only the ones someone wrote down.

Risk and importance are different. Risk says how bad a gap could get, and sets how often proof is checked and what the workshop decides in the room. Importance says what to do first. A High risk item is always Essential or Important, and `check_items.py` checks that.

The map shows importance in the side panel and as a filter. It does not mark or count it on the map itself, so that no level takes over the picture.

## Setup guidance

`setup` says what being set up looks like and what proof to expect. Every active item has it since 28 December 2026. Write it for any new or merged item; an item without it shows no section. `check_items.py` checks the shape.

- `in_place`: 3 to 5 lines, each with a kind (Written rule, Setting, People, Routine, Tool or Record). Name categories, never products.
- `status`: what Have it, Partial and Missing mean for this item, in the words the sheet uses. Have it means it is in place. It never asks for proof, which the sheet tracks separately.  A team should fit exactly one of the three, and Have it must cover the point of the item, not only that a page exists.
- `proof`: 1 to 3 things a person can look at, how, and how often. Use at least one that shows the thing working, not only that a document exists. For high-risk items check at least every 3 months, medium 6, low 12, to match the sheet's limits. Never ask anyone to read private notes, health details or one person's answers.
- `proof_example`: one or two sentences a team might write under "How we know it works". Made up, and it names no organization.
- `small_team`: optional. Use it when a team of one to three would do something different.

It must agree with the item's decision, steps, signs and measure.

## Practice notes

Each item has `practice`: `anti_patterns` (2 to 4), `key_questions` (1 to 3), `signs` (1 to 3), `measure` (one), and `depends_on` (item IDs this one builds on). `see_also` lists outside framework items that cover the same ground; it is generated from `references/crosswalk.json` by `python3 scripts/refresh_see_also.py --write`, so change the crosswalk, not `see_also`. `check_items.py` rejects an item with empty practice notes or a dependency on a missing item.

## Roles

`roles/roles.json` is the list of roles. Each item answers three plain questions (set on 30 December 2026; no RACI):

- **Who decides?** (`roles.decides`) Makes the choice on the card and so sets the rule. Calls made each time, such as approving one launch, stay in the page text.
- **Who does the work?** (`roles.does`) The one role with it on its to-do list. Following a rule does not count.
- **Who gives approval?** (`roles.approves`) Can stop the choice, but does not pick the answer. Always one named role, and empty on most items.

`decides` and `does` take one of three forms: `tl` (that role); `pick:tl` ("Pick someone, often the tech lead": it matters that one person has it, not which role; use it sparingly); `team:tl` ("The team, led by the tech lead": it would fail if one person did it alone). `roles.works_with` lists who helps, and `roles.note` is an optional short sentence shown with who does the work.

Each role also has a `team`, which sets its row in the map's "Steps by team" view. Add or rename a role in the list first; the build rejects an item that names a role not in the list, and an approver who also decides. The sheet shows these answers but does not change them: edit them in `items/`.

A role can have two pictures, named by its id. `roles/portraits/<id>.webp` (288 px square) shows on the roles page; the build puts it inside the page, so keep each one under about 10 KB. `roles/drawings/<id>.svg` shows beside the role on capability pages; its lines use `currentColor` and its filled shapes use `class="p"`, so both change in night mode. Both are optional: without them, the roles page shows no picture and the capability pages show the icon. The people are made up and drawn with AI, and the pages say so. A picture must not suggest that a kind of person belongs in a role, so keep the set varied.

## Build and check

```
python3 scripts/build_all.py            # checks items, builds everything, validates; stops at the first failure
python3 scripts/build_all.py --layout   # also checks every diagram in a browser (needs playwright + chromium)
python3 scripts/check_items.py --due    # what is due for review, and why
```

The build fails on: missing fields, leftover `"TODO"`, an item with no owner, two items sharing a number, a journey step pointing at an inactive item, an item missing from the journey, an explainer that breaks the schema.

## Keeping it current

- Each item has an owner, a last-reviewed date and a review period (6 months by default).
- `facts_to_recheck` lists anything known to be shaky: licenses written from memory, a deadline legal has not confirmed, content copied during a split.
- On the first Monday of each quarter, `.github/workflows/review.yml` opens one issue listing every item that is overdue or has facts to recheck. Work through it, then mark each item reviewed.

## The sheet

A group keeps its own copy. To make one, run `python3 scripts/sync_sheet.py rows sheet.csv`, open the file in a spreadsheet and name the tab "Inventory".

The sheet is where a group records its own view: Is it set up?, How sure are we? and Phase, plus its own decisions: Our decision, Decided by and Date decided, and its proof: How we know it works and Last checked. The decisions and the proof stay in the sheet; the scripts never copy them into `items/`. Everything else mirrors `items/`. Columns R to AH are in one collapsed group.

The "This week" tab lists what to fix first. It is one live formula in A9 that reads the Inventory tab, so nobody types in the list. The month limits in D4 to D6 are the team's to change. `scripts/weekly_view.py` holds the formula and the edits that build the tab. "Set up" means exactly "Have it": a decided capability marked Partial, Missing, Not sure or Not assessed counts as not set up. Proof with no date, or with a date the sheet cannot read, counts as too old.

To add or move a column, change the sheet and `COLS` in `scripts/sync_sheet.py` together. Both sheet scripts read that list and stop if a header is missing or renamed.

- `python3 scripts/sync_sheet.py pull inventory.xlsx` reports what the sheet would change; add `--write` to apply. Update the sheet from `items/` first, or an old sheet copies old labels back. With `--write` it copies the team's assessment into `items/` and lists any reference cell someone edited in the sheet. Those edits are not imported: make them in `items/`.
- `python3 scripts/sync_sheet.py rows rows.csv` writes rows from `items/`, for adding new items to the sheet or rebuilding it.
- The three label columns (Comes from, Reaches, Travels as) can also be changed by the team in the sheet; `pull` imports them and logs each change in the item's history.
- Rows are matched on column W, Item ID (permanent). Sorting or filtering the sheet is safe.

## Generated files

Never edit these; the build overwrites them: every `.json` file in `data/`, `explainers/content/` and `site/`. They are listed in `.gitignore`.

## The design workshop

`workshop/build.py` holds the words, the agenda and the rule for what is decided in the room: High risk if missing, or five or more others build on it. Changing an item's risk level, its Builds on links or its Needed by can move it between the lists. The build stops if any common kind of group would have more decisions than the two days hold, or if the agenda times do not add up.

## A group's model on one page

With an AI assistant such as Claude, ask: "Make the one-page model from this sheet." It reads the group's sheet and runs `scripts/model_view.py` with the group's name, its workshop link (which holds its 12 answers) and a folder that belongs to the group. The script refuses to save in this repo. The page is a snapshot with a date; the sheet stays the current version.

It counts the same way the "This week" tab does, so change both together: in place means exactly "Have it", and proof that is too old does not count. If the group changed its month limits on that tab, pass them with `--months`.

The sample at `site/model-sample.html` comes from `model/larkway.json`. Its facts follow `docs/LARKWAY.md` and the item pages, so when one of those changes, check it too.

## Checking a group's decisions

With an AI assistant such as Claude, ask: "Run the decision check on this sheet." It reads the group's sheet, runs `scripts/check_decisions.py prepare`, judges the pairs that have both answers, and runs `report`. The steps and the judge's rules are at the top of the script. The report is one page, saved in a folder that belongs to the group. The script refuses to save it in this repo.

- **Gaps** are certain. They come from the Builds on links in `items/`.
- **Clashes** are a judgment. They come from `conflicts/pairs.json`: two items, the question that settles it, what a clash looks like, and what only looks like one. Add a pair when two answers clash and the check missed it. Pairs point at permanent IDs, so when an item is merged, split or retired the build stops until its pairs are fixed.
- **Before changing the judge's rules or the pairs**, rerun the made-up Larkway sheet with a judge that has not seen the answer key: `python3 tests/test_check_decisions.py questions DIR`, then `score DIR`.
