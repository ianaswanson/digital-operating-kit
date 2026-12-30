# Card fields: tools and the key decision

For each item write a JSON entry keyed by NID:

{
  "4.6": {
    "common": ["2 to 5 strings: commercial products, platform features (GitHub, Azure, Microsoft) and named practices or standards. Source-available tools (BUSL, Elastic License, FSL, SSPL) go here, marked e.g. 'Liquibase (source-available since v5)'."],
    "open_source": ["0 to 4 strings: tools under an OSI-approved license (MIT, Apache 2.0, GPL, MPL, BSD, LGPL, AGPL), each with a short role, e.g. 'Flyway Community (Apache 2.0)'. Empty list if there is no real open source option, as for most policy or people items."],
    "decision": "1 to 3 plain sentences, at most about 55 words. The main technical architecture decision or best-practice call a lead engineer makes for this item, the usual default for a small team, and the key tradeoff. Name concrete tech where it matters (for example: 'Database changes go forward only as numbered migrations the pipeline runs; rollback means a new forward migration. The tool follows the stack: Prisma Migrate for TypeScript, EF Core for .NET, Alembic for Python, Flyway or Liquibase to stay language-neutral.'). For non-technical items, give the main design decision of the process (who decides, how often, where it lives)."
  }
}

Rules:
- Read data/inventory.json (the item), data/cards.json (existing story, description and examples) and the item's explainer in explainers/content/<NID-with-dash>.json so the card agrees with the page.
- Verify licenses and current status on the web before you write. Do not call something open source unless its license is OSI-approved. Note retired or renamed products correctly (known: Azure AD B2C closed to new customers; Microsoft Playwright Testing retired; Azure Blueprints retiring; Opsgenie shuts down in 2027; Grafana OnCall OSS archived; Azure AI Foundry is now Microsoft Foundry; GitHub Advanced Security split into GitHub Secret Protection and GitHub Code Security; Terraform is BUSL, OpenTofu is MPL 2.0; Purview Unified Catalog moving into Fabric; Material for MkDocs in maintenance mode; Docker Desktop needs a paid license for government; Soda Core license unclear, check).
- Plain English, no em or en dashes. Explain the default and tradeoff; do not overclaim certainty.
