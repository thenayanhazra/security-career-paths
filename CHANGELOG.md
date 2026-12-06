# Changelog

Notable dated editions and content updates to **Security Career Paths**.

This guide uses dated releases (`YYYY.MM`) to record major industry refreshes—certification changes, new frameworks, added paths and tooling improvements.

## [2026.12] — December 2026

Major expansion to **20 career paths**, **13 guides**, **4 interactive tools** and **6 JSON datasets**:

### New career paths (18 → 20 paths)
- Added **[Security awareness, culture and human risk management](paths/security-awareness-culture.md)** under **Govern** (PR #13), expanding Path Finder work styles and career-changer entry routes.
- Added **[Hardware, IoT and embedded security](paths/hardware-iot-security.md)** under **Build** (PR #18), covering firmware extraction/emulation (`OWASP IoTGoat`, `Binwalk`, `EMBA`, `QEMU`, `Ghidra`), UART/JTAG/SWD, secure boot, automotive (ISO/SAE 21434) and medical threat modelling (`MITRE EMB3D`), plus glossary terms (`Firmware`, `JTAG / UART`, `Secure boot`).

### Interview preparation section & interactive practice hub
- Added **[Interview preparation](guides/interview-preparation.md)** covering the 6 typical interview stages, universal & path-specific prep checklists, STAR-T story templates, a two-week prep plan, **40 structured Q&As** tagged by seniority level (`Entry`, `Mid`, `Senior`) across all 6 path families plus live scripting and behavioural rounds, **17 common points of failure**, and post-interview debrief/offer evaluation (PR #19, PR #20, PR #21).
- Built interactive **[Interview Prep](https://thenayanhazra.github.io/security-career-paths/interviews.html)** (`data/interviews.json`) featuring category & level filters, live search, URL query state, collapsible 6-stage loop reference, *Mock me* random question picker, *Practised ✓* progress tracking (`localStorage`), and a Points of Failure grid.
- Linked every path's `Ready to apply` section directly to its matching Interview Prep scenarios, and refocused [Interviews and portfolios](guides/interviews-and-portfolios.md) on concrete portfolio templates and evidence.

### Practice labs & content updates
- Balanced cloud hands-on labs across AWS, Microsoft Azure / Entra ID and Google Cloud in [Cloud security](paths/cloud-security.md) and [Practice labs and platforms](guides/practice.md) with `BadZure`, `Microsoft Sentinel Training Lab`, `AzureGoat`, `GCPGoat` and `The Ultimate Cloud Security Championship` (PR #17).
- Aligned AI governance framework control count (40 controls) and hardened weekly link-checker permissions (PR #15).

### Web edition, SEO & validator upgrades
- Fixed mobile navigation drawer across all non-sidebar pages, eliminated dark-mode FOUC, made Path Finder work styles and counts fully data-driven, and shipped a timeless social preview card (`og-card.jpg`) (PR #16).
- Added SVG favicon, branded `404.html`, `sitemap.xml`, `robots.txt`, canonical/OG URLs, glossary deep-link anchors (`#term-<slug>`), print CSS, URL-synced state on all 4 interactive tools, and automated checks for undefined CSS custom properties and structured JSON completeness in `scripts/build_site.py --check`.

## [2026.11] — November 2026

Initial comprehensive edition, expanded across four milestones:

### Career paths (18 paths across 6 families)
- **Defend:** Security operations, Detection engineering, Vulnerability management, Incident response and digital forensics, Threat intelligence
- **Attack and assess:** Offensive security, Vulnerability research
- **Build:** Application and product security, Cloud security, Security engineering and architecture, Identity and access management, OT and industrial security
- **Govern:** Governance, risk and compliance, Privacy
- **AI security:** AI security engineering, AI red teaming, AI governance and assurance
- **Leadership:** Security leadership
- Every path includes uniform sections covering daily work, role progression mapped to **NICE v2.2.0** (April 2026) and **ENISA ECSF**, skills, routes in, candid **Trade-offs**, free learning resources, 4–5 hands-on practice exercises, concrete **Ready to apply** checkpoints, certifications, and reciprocal neighbouring paths.

### Cross-cutting guides (12 guides)
- *How to choose a path*, *Foundations*, *Getting your first role*, *Interviews and portfolios*, *Where security teams sit* (employer types and US, EU, UK, India, Australia/ASD Essentials & Singapore context), *Moving between paths*, *Advancing past mid-level* (Staff+ IC and management), *Certifications by path and level*, *Practice labs and platforms*, *Working with AI in security*, *Staying current*, and *Glossary*.
- Reflects 2026 certification updates: CompTIA Security+ V8 (`SY0-801`), CompTIA `SecAI+`, GIAC `GAIPS`/`GASAE`, ISACA `AAISM`/`AAIA`/`AAIR`, ISC2 CC free programme closure (May 2026), and OWASP Top 10 for LLM and Agentic Applications (2026).

### Web edition, interactive tools & machine-readable data
- Published searchable static documentation site on GitHub Pages with light/dark theme, sticky family sidebar, TOC scrollspy and keyboard search (`/` or `⌘K`).
- Added three client-side tools built directly from canonical Markdown: **Interactive Path Finder**, **Certifications Explorer**, and **Career Transition Map**.
- Exported CC BY 4.0 JSON datasets (`paths.json`, `certifications.json`, `transitions.json`, `guides.json`, `search-index.json`).

### Quality & community automation
- Automated structure, cross-reference, Mermaid diagram, certification-parity and local-link validation (`scripts/validate.py`).
- Automated static site build and internal HTML link checks (`scripts/build_site.py --check`).
- Weekly external link checking (`links.yml`) with automatic issue reporting on scheduled failures, plus monthly review-staleness checks (`staleness.yml`).
- Issue templates for resources, corrections, and new path / regional perspective proposals, plus PR checklist and Code of Conduct.
