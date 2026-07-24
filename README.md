# AMZ Title Skill

> Amazon product title compliance generation skill based on the 2026-07-27 official title regulations.

## Install & Publish

### Install as a WorkBuddy skill (recommended)

Clone this repo into your skills directory; WorkBuddy auto-loads it by trigger keywords:

```bash
# User-level (available across all projects)
git clone https://github.com/<your-username>/amz-title-skill.git ~/.workbuddy/skills/amz-title-skill

# Project-level (team-shared, lives inside your project repo)
git clone https://github.com/<your-username>/amz-title-skill.git .workbuddy/skills/amz-title-skill
```

Install the runtime dependency (required to read Excel reports):

```bash
pip install openpyxl
```

### Install from the zip

Download `amz-title-skill.zip`, extract the inner `amz-title-skill/` folder into `~/.workbuddy/skills/`.

### Publish to a skill marketplace

- **SkillHub (WorkBuddy official community market)**: in the WorkBuddy client open *Skills → Publish to SkillHub*, upload `amz-title-skill.zip`, fill in name / category / tags, and submit for review (usually 1–3 business days).
- **ClawHub (clawhub.ai)**: sign in with GitHub, choose *Publish Skill*, upload the same `amz-title-skill.zip` (or link this repo), and submit for review.

Before publishing, ensure `name` and `version` in `manifest.yaml` match the `SKILL.md` frontmatter.

## Overview

This skill generates Amazon product titles (≤75 characters) and item highlights (≤125 characters) that comply with the new Amazon title requirements effective July 27, 2026.

### Key features

- Rule-verified compliance (16 official rules T1-T16, sourced from Amazon Seller Central)
- Multi-source keyword weighting (rank + conversion + demand priority + identity boost)
- 8-dimension compliance validation (character limit, banned words, word repetition, phrase format, special characters, capitalization, numerals, info ordering)
- TOP 3 candidate titles with scoring rationale
- Data quality pre-check (search term report completeness, ASIN filtering, attribute consistency)
- Degraded mode when optional data is missing

## Rule basis

| Item | Value |
|---|---|
| Rule version | AMZ-TITLE-2026-07-27 (verified) |
| Effective date | 2026-07-27 |
| Title limit | ≤75 characters (including spaces) |
| Highlights limit | ≤125 characters (including spaces) |
| Excluded marketplaces | Saudi Arabia, Egypt, Turkey, UAE |
| Excluded product types | Media |

Official sources:
- [Amazon Seller Central announcement](https://sellercentral.amazon.com/seller-forums/discussions/t/dd1d25ab-aa56-4a62-b49c-00df4b507252)
- [Title requirements page](https://sellercentral.amazon.com/help/hub/reference/external/GYTR6SYGFA5E3EQC)
- [Policy change page](https://sellercentral.amazon.co.uk/help/hub/reference/external/GQHQGBTD7XB7EECN)

## Project structure

```
.
├── SKILL.md                    # Skill definition (13 sections, v3.1)
├── references/
│   └── github-research.md      # 8-project comparative research
├── scripts/
│   ├── calc_weights.py         # Keyword weight calculation + title generation
│   ├── extract_keyword_data.py # Keyword/search term data extraction
│   └── read_reports.py         # Excel report reading utility
├── examples/
│   ├── results/                # 4 desensitized run result examples
│   │   ├── B0EXAMPLE001-title-skill-result.md
│   │   ├── B0EXAMPLE002-title-skill-result.md
│   │   ├── B0EXAMPLE003-title-skill-result.md
│   │   └── B0EXAMPLE004-title-skill-result.md
│   └── data/                   # Mock Excel data for testing
│       ├── sample-keywords.xlsx
│       └── sample-search-terms.xlsx
├── README.md
├── LICENSE
├── .gitignore
└── CONTRIBUTING.md
```

## Usage

### As a WorkBuddy skill

Place the skill folder in `~/.workbuddy/skills/amz-title-skill/` (user-level, all projects) or `.workbuddy/skills/amz-title-skill/` (project-level, team-shared), then invoke via the Skill tool.

Or clone this repo directly:

```bash
git clone <your-repo-url> ~/.workbuddy/skills/amz-title-skill
```

### Standalone scripts

```bash
# Install dependency
pip install openpyxl

# Run weight calculation on mock data
python scripts/calc_weights.py

# Extract keyword data
python scripts/extract_keyword_data.py

# Read report structure
python scripts/read_reports.py
```

> Scripts use relative paths to `examples/data/`. Replace mock xlsx files with your real reports to run on actual data.

## Weight formula

```
final_score = 0.45 × rank_norm + 0.30 × search_norm + 0.25 × demand_score + identity_boost
```

| Component | Weight | Source |
|---|---|---|
| rank_norm | 0.45 | ABA keyword rank |
| search_norm | 0.30 | 90-day search term orders + conversion |
| demand_score | 0.25 | Demand match priority (P0-P3) |
| identity_boost | ±0.15 to -1.00 | Attribute verification / category match |

## Compliance checks (10 items)

1. Character limit (title ≤75, highlights ≤125)
2. Banned words filter
3. Word repetition (≤2 per word per field)
4. Phrase format (no full sentences)
5. Special characters (no ! $ ? _ { } ^ ¬ ¦)
6. Non-language ASCII (no Æ Š Œ Ÿ Ž)
7. Capitalization (title case, no ALL CAPS/lowercase)
8. Numerals (use digits, not spelled out)
9. Info ordering (brand → type → attributes → color → size → model)
10. Comma-separated highlights

## Version history

| Version | Date | Key changes |
|---|---|---|
| v1.0 | 2026-07-22 | Initial QWEN-based draft |
| v2.0 | 2026-07-23 | Official rule verification (T1-T16), GitHub research (8 projects) |
| v3.0 | 2026-07-23 | First-run review improvements (data pre-check, Python templates, TOP 3 candidates) |
| v3.1 | 2026-07-24 | Keyword combination weighting (§6.10), multi-type coexistence (§6.6.2), two-phase packing (§6.8) |

## Examples

See `examples/results/` for 4 desensitized run results covering different product types:
- B0EXAMPLE001: Extension cord (US marketplace)
- B0EXAMPLE002: Power strip cube (US marketplace, child variant)
- B0EXAMPLE003: European travel plug adapter (US marketplace)
- B0EXAMPLE004: UK to US plug adapter (UK marketplace)

## License

MIT — see [LICENSE](LICENSE).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). All ASINs, brand names, and sales data in this repository are desensitized examples.
