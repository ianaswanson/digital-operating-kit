# Digital Operating Kit

A free kit for deciding how your digital team will work. It lists 246 things a group needs to build, run, govern and staff digital products, in 14 areas, and the decision each one asks you to make.

Use it for a whole organization or one part of one. You tell it what kind of group you are, and it shows which capabilities apply to you.

## What is in it

- **The map**: every capability, with search and filters. It opens on a picture of the whole organization. You can also arrange it by the path work takes, by team, by subject or by who decides. Open one to see the decision, the usual default, the tradeoff and the risk if it is missing.
- **A page for each capability**: what it is, why it matters, how it works, when to use it and an example.
- **A two-day workshop**: takes a group from a few questions about itself to a first operating model.
- **A story**: Larkway, a fictional ride-hailing app, using the capabilities to build one product.
- **Roles**: who usually does what.
- **Checks**: find gaps and clashing choices in your answers, and show your model on one page.

It explains choices. It does not recommend products, and it is not legal advice. Laws and tools change, so check anything that matters to you against its source.

## What it leaves out

The kit covers building, running, governing and staffing digital products. It leaves out what any business needs, with or without a digital product:

- Bookkeeping, cash, payroll and company tax. Sales tax on what the product sells is in Billing and payments.
- Insurance.
- Marketing as a function: advertising, brand, the company name and trademarks. Launching a product and its website are in.
- Rights to the pictures, fonts and text a product uses. Code licenses and AI output are in.

## See it

You need Python 3.12 or later.

```
python3 scripts/build_all.py
```

Then open `site/index.html`.

To run the workshop you also need a sheet to write your answers in:

```
python3 scripts/sync_sheet.py rows sheet.csv
```

Open `sheet.csv` in a spreadsheet and name the tab "Inventory". Keep your answers in your own files, not in this repo.

## Suggest a change

Open an issue if something is wrong, missing or out of date, with a source if you have one. To make a change yourself, read [CONTRIBUTING.md](CONTRIBUTING.md).

## How it was made

Ian Swanson directed the work and made the decisions. Much of the text was drafted, researched and reviewed with Claude, an AI model made by Anthropic. The capabilities were compared with twelve outside frameworks and a UK government list of digital roles; the matches are in `references/crosswalk.json`. Those frameworks belong to their owners, and none of them endorses this kit.

## License

- **Text, diagrams and data**: [Creative Commons Attribution 4.0](LICENSE) (CC BY 4.0). Use it, change it and sell it, as long as you give credit, link to the license and say if you made changes.
- **Code**: [MIT](LICENSE-CODE). This covers the scripts, page builders, styles and tests.

Some files hold both, such as `journey/journey.py` and `workshop/build.py`: the words are CC BY 4.0 and the code is MIT.

A credit line you can copy:

> Based on the Digital Operating Kit by Ian Swanson, licensed under CC BY 4.0. Changes were made.
