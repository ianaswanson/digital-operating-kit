# Explainer content schema

Each item is one JSON file at explainers/content/<NID with dot replaced by dash>.json, e.g. 5-11.json.
A renderer turns it into a page with diagrams. You write content only, no HTML.

## Reader
A college sophomore on their first tech internship. Works in tech daily (knows server, API, database, deploy, login).
Has never used this particular thing. Smart: no childish analogies. Not a specialist: every term beyond everyday tech
goes in the glossary. Test each paragraph: could that intern repeat it to a teammate after one read?

## Setting
Pages are neutral: they describe the capability for any group, not one organization's setup. Add "setting": "neutral" at the top of the JSON.
- American spelling (license, color, center, traveler, on-call rotation). `scripts/american_spelling.py` fixes it and the build checks it. Official names and source titles keep their own spelling.
- Larkway's dates, targets, cast and incidents are settled in `docs/LARKWAY.md`. Check it before writing a date or a number.
- The worked example (example.story, why.before/after, how.edge_cases) is set at Larkway, a fictional ride-hailing app that works like the ride apps most people already use: second year, about 40 staff, three product teams, building "Scheduled rides for business" (companies book staff airport rides up to seven days ahead, upfront price, one monthly invoice; an AI model estimates future prices and high ones go to a person). Cast: Priya (Product lead), Sam (Designer and researcher), Omar (Tech lead), Jess (Developer), Wen (Data lead), Leo (Data engineer), Nadia (Head of Larkway for Business, the business owner), the CTO (Executive sponsor, and IT executive for funding, hiring, vendor and policy decisions). Use them by role. Larkway is fictional: claim nothing about any real company.
- Items that apply only to government or to a team inside a larger organization are set at the City of Alder Falls, a fictional mid-sized city, whose small digital services team builds an online permits and licensing service. Cast: Maya (Product lead), Dev (Developer), Ruth (Records and privacy officer), Carlos (Service owner, permits manager), the city's central IT office.
- Name no real organization as the setting. Name tools only as common examples of a category, with alternatives (for example "GitHub, GitLab or Bitbucket"), never as the one the team uses. Diagram labels name the category ("Cloud account", "Source host"), not a product, unless the product is the item itself.
- Role labels use the roles list: Product lead, Designer and researcher, Developer, Tech lead, Platform and operations lead, On-call responder, Data lead, Data engineer, Team manager, Delivery manager, Content designer, Support lead, IT executive, Executive sponsor, Service owner, Communications and web, IT security, IT architecture and governance, Records and privacy, Legal counsel, Procurement, Human resources, Finance and budget, Users and customers.

## Writing rules
Plain language, active voice, short sentences. No preamble, no padding. Explain, do not recommend.
No em dashes. Do not explain jargon with more jargon. Body length across all sections about 700 to 1,100 words.
Every claim checkable: use WebSearch/WebFetch to confirm current facts (names, versions, maintainers, whether still common).

## Marking glossary terms in body text
Wherever a glossary term appears in any body text field (answers, paragraphs, list items, persona text, story),
write it as [[slug|the words as they appear]]. Mark EVERY occurrence, not just the first.
Example: "Changes go through a [[pull-request|pull request]] and the [[pipeline|pipeline]] applies them."
Do NOT mark terms in diagram fields: context.*, how.zones, how.steps.*, when.* stays allowed (it is body text),
example.timeline.* (diagram), personas.role (short label).

## JSON shape (all fields required unless marked optional)
{
  "nid": "5.11",
  "name": "Infrastructure as code",
  "what": {
    "answer": "One sentence a reader could say out loud.",
    "category": "One or two sentences: what kind of thing it is (practice, tool, service, pattern, policy) and what it sits next to.",
    "analogy": "optional: one sentence analogy, adult and precise",
    "analogy_breaks": "optional: one sentence on where the analogy breaks"
  },
  "context": {
    "center": "Short label for the thing (max 24 chars)",
    "boxes": [ {"label": "Neighbor system or role (max 22 chars)", "relation": "1-4 word verb phrase, e.g. 'stores the files'", "side": "left|right"} ]
  },  // 3 to 5 boxes
  "why": {
    "answer": "One sentence: the problem it solves, stated as the failure without it.",
    "paragraphs": ["1-2 short paragraphs"],
    "gains": ["2-4 short bullets"],
    "costs": ["1-3 short bullets"],
    "before": "optional: one line picturing life without it",
    "after": "optional: one line picturing life with it"
  },
  "who": {
    "answer": "One sentence.",
    "personas": [
      {"role": "Platform and operations lead", "icon": "one of the icon names below",
       "interaction": "builds it | configures it | approves through it | uses what it produces | never sees it but feels it when it fails, in a short phrase",
       "cares": "what they care about, one short sentence",
       "frequency": "e.g. 'Daily', 'Every release', 'A few times a year'"}
    ]
  },  // 3 to 5 personas, at least one non-technical (department owner, approver, resident, records officer)
  "how": {
    "answer": "One sentence on the mechanism.",
    "zones": ["Where step happens, e.g. 'Laptop', 'GitHub', 'Azure'"],   // 2 to 4 zones
    "steps": [
      {"zone": 0, "icon": "icon name", "title": "Max 18 chars", "detail": "Max 34 chars, one real detail (a filename, command, value)",
       "arrow": "1-3 words for the arrow INTO this step (omit or empty for step 1)", "person": "optional: short label if a person must act at this step, e.g. 'Reviewer approves'"}
    ],   // 4 to 10 steps, in order
    "walk": ["One short line per step, same order, explaining it. Glossary marks allowed."],
    "edge_cases": ["optional: 1-3 lines answering obvious 'what if' questions, e.g. what if the approval never comes"]
  },
  "when": {
    "answer": "One sentence.",
    "fit": ["3-5 short bullets"],
    "nofit": ["2-4 short bullets"],
    "alternative": "One sentence naming the common alternative for the poor-fit cases."
  },
  "example": {
    "answer": "One sentence summary of the story.",
    "story": ["3-5 short paragraphs: who wanted what, what happened, where the thing stepped in, outcome, and what would have happened without it. Use the personas by role. No code, no setup steps."],
    "timeline": [ {"when": "Max 12 chars, e.g. 'Tuesday 9am'", "what": "Max 40 chars"} ]   // 3 to 6 moments
  },
  "glossary": [
    {"slug": "pull-request", "term": "Pull request", "def": "One or two plain sentences. No undefined jargon.", "example": "optional: short 'for example' clause"}
  ],  // every term marked anywhere in the body must have an entry; include acronyms. 6 to 20 entries typical.
  "sources": [ {"title": "Page title", "url": "https://..."} ],   // 2 to 5 pages you actually opened
  "source_note": "One line: what the page was drawn from and the date, e.g. 'Drawn from Microsoft Learn and HashiCorp docs, read 21 December 2026.'"
}

## Icon names (use exactly these)
person, people, laptop, code, git, pipeline, cloud, server, database, shield, lock, key, doc, check, alert, chart,
chat, clock, gear, search, mail, phone, globe, building, money, robot, flag, list, eye, bug

## Validation
After writing each file, run: python3 explainers/validate.py <file>  and fix every error it reports.
