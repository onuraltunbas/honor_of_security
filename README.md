# honor_of_security

Agent skill for authorized, low-impact external website reviews (security, availability, mobile UX, checkout flow, performance, SEO, accessibility, and compliance) producing a formal, evidence-based PDF report.

## Overview

`honor_of_security` defines a repeatable audit protocol for AI assistants that can read files and execute commands (or follow the steps manually with user-supplied outputs). It relies strictly on publicly accessible resources, avoids destructive or high-rate traffic, and separates verified observations from inferences and unverified items.

## Operating Constraints

- **Explicit authorization:** Requires confirmation of site ownership and approval before testing begins.
- **External and passive:** Public pages, headers, DNS/TLS metadata, and client-side assets only. No authentication attempts, fuzzing, injection, access-control bypass, order creation, or load testing.
- **Rate limiting:** One request stream at a time (crawl and browser tests never overlap), minimum 3 s delay between requests, immediate stop on HTTP `429` or repeated `5xx`/network errors. No bot-check bypassing.
- **Evidence-first:** Every finding must reference saved raw responses, headers, timings, or screenshots kept in a permanent folder. No fabricated metrics.
- **No overclaiming:** Positive results state only what was tested, and every type of check performed is disclosed in the report.
- **Untrusted content handling:** Target site content is treated strictly as data, never as instructions to the agent.
- **Privacy:** Sensitive values and personal data are masked and never sent to third-party services.

## Repository Structure

```text
honor_of_security/
├── SKILL.md               # Audit protocol, rules, severity model, verification, disclaimer
├── scripts/
│   ├── crawl.py           # Stdlib sitemap crawler with rate limiting and error stops
│   ├── report.py          # Stdlib HTML/PDF report builder (A4 monochrome layout)
│   └── example.json       # Minimal report input template
├── LICENSE
└── README.md
```

## Requirements

- **Python 3.9+** (standard library only; no `pip` dependencies)
- **Chrome, Chromium, or Microsoft Edge** (optional, required only for headless PDF export; without it `report.py` outputs an `.html` file ready for browser print-to-PDF)

## Installation

### Claude Code

```bash
git clone https://github.com/onuraltunbas/honor_of_security.git ~/.claude/skills/honor_of_security
```

Invoke the skill with `/honor_of_security`.

### Other Skill-Compatible Agents

Clone or copy the repository directory into the agent's configured skills directory (for example, `~/.agents/skills/honor_of_security` or the platform's equivalent path).

### Chat Interfaces Without Shell Access (ChatGPT, Gemini, etc.)

Upload `SKILL.md` and the contents of `scripts/` to the session and instruct the assistant to follow `SKILL.md`. When command execution is unavailable, run the scripts or checks locally and provide the raw outputs for analysis.

## Usage

### 1. Guided Audit Workflow

Trigger the skill and provide the target domain, proof/confirmation of authorization, exclusions, recipient, author name, and report version. The full protocol in `SKILL.md` covers:

1. Scope definition and authorization confirmation
2. Passive collection (DNS, SPF, DMARC, CAA, TLS, redirects, headers, cookies, `robots.txt`, sitemap, `security.txt`, 404 behavior, periodic homepage availability checks)
3. Desktop and mobile (390 px) browser review (LCP, CLS, layout/tap targets, consent banner behavior, checkout flow prior to submission)
4. Inspection of served client-side code for exposed secrets, unsafe sinks, token storage, and third-party scripts
5. Explicitly scoped unauthenticated `GET` checks on sensitive endpoints (stop immediately if unexpected data is returned)
6. Admin panel exposure review: a short list of common paths, one slow `GET` each, plus what the served code reveals about 2FA and sessions. The login form is never submitted
7. Content and compliance review against official sources (stated as observations, not legal advice)
8. Four-pass verification prior to delivery (evidence/numbers, technical accuracy/remediation safety, legal wording/disclaimers, language/layout/cross-references)

### 2. Polite Sitemap Crawler

```bash
python3 scripts/crawl.py https://example.com evidence 100
```

Arguments:

| Position | Description | Default |
|---|---|---|
| `1` | Base URL (`https://example.com`) | Required |
| `2` | Output directory | Required |
| `3` | Maximum pages to fetch | `100` |

Behavior:

- Reads `/sitemap.xml` (follows up to 20 sitemap index entries on the same host, stripping `www.`).
- Sends requests one at a time with a 3 s delay between them.
- Stops on HTTP `429` or 2 consecutive `5xx`/network errors.
- Writes raw response bodies to `<out>/pages/XXXX.html` and metadata (`url`, `code`, `seconds`, `bytes`, `headers`, `file`) to `<out>/crawl.jsonl`.

### 3. Report Builder

Copy `scripts/example.json`, populate it with verified findings and evidence, then generate the PDF:

```bash
cp scripts/example.json report.json
python3 scripts/report.py report.json report.pdf
```

All string values are HTML-escaped during rendering. The generated report uses a plain A4 black-and-white print layout including cover page, table of contents, summary sections, severity counts, finding table, detailed finding cards, and trailing sections (remediation plan, authorization, and disclaimer).

If no supported Chromium-based browser binary is found, `report.py` writes `<output>.html` and exits with instructions to print it to PDF manually.

#### Report JSON Keys

| Key | Purpose |
|---|---|
| `lang` | HTML language attribute (e.g., `en`, `tr`) |
| `title`, `target`, `author`, `version`, `recipient` | Cover metadata (`date` is optional; defaults to current timestamp) |
| `labels` | Localized UI labels for tables and headings |
| `severities` | Ordered severity list used for validation and summary counts |
| `before` / `after` | Sections accepting `title` plus `text` (paragraphs), `list` (bullets), and/or `table` (row matrix with header row) |
| `findings` | List of objects with `severity`, `title`, `component`, `description`, `impact`, `evidence`, `recommendation` (optional `id`; auto-assigned as `F-01`, `F-02`, ...) |

### 4. Redacted Copy

`SKILL.md` also describes how to prepare a redacted copy for third parties, with sensitive text removed from the file rather than covered.

## Contributing

Lessons from real reviews are welcome as short, general rules in `SKILL.md`. Do not include client names, domains, addresses, findings, personal data, local paths, or secrets.

## Limitations and Legal Notice

- This skill is not a penetration test, security certification, guarantee, or legal opinion.
- The included disclaimer template does not substitute for written authorization from the asset owner or legal counsel.
- Only use this repository against systems you own or have explicit permission to review.

## License

Licensed under the [MIT License](LICENSE).
