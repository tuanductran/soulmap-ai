# Changelog

All notable changes to this repository will be documented in this file.

This project is content-first (knowledge base + scripts). Versioning communicates
stability and breaking changes in behavior.

## v0.16.0 (2026-12-02)

### Feat

- **claude**: add plugin manifest and focus integration docs
- **dev**: watch source changes and audit repository resources

### Fix

- **governance**: use canonical build command (#1083)
- **skills**: replace stale master-prompt reference in research-backing (#1080)
- **audit**: resolve Docker Action container-root imports (#1073)

## v0.15.1 (2026-11-21)

### Fix

- **claude**: close direct-push refspec bypasses (#1050)
- **claude**: validate every eval dataset after edits (#1049)
- **safety**: retain intensified and unqualified destiny detection
- **safety**: preserve hedged diagnosis refusals and catch direct destiny claims
- **evals**: separate input routing from output safety status
- **safety**: detect explicit diagnosis and destiny assertions

## v0.15.0 (2026-11-18)

### Feat

- **benchmark**: add Markdown read benchmark harness (#697)
- **devtools**: build both artifacts and add local dev extraction

### Fix

- use CommonMark code blocks in Markdown contract guard (#1039)
- ignore fenced code in runtime knowledge parsers (#1038)
- exclude fenced examples from runtime registry validation (#1037)
- enforce CommonMark fence indentation in Markdown audits (#1035)
- prevent stale Markdown knowledge cache across platforms (#1034)
- **packaging**: reject Windows-unsafe archive member paths (#1033)
- **evals**: fail closed on empty evaluation selections (#1032)
- **release**: fail closed on invalid provenance inputs (#1031)
- **packaging**: constrain marketplace paths to shipped Skill roots (#1030)
- **tooling**: preserve lock file inode between runs (#1029)
- **audit**: resolve orchestration knowledge from target root (#1028)
- **packaging**: bind artifact hashes to canonical files (#1027)
- **packaging**: validate marketplace skill paths (#1026)
- **packaging**: reject symlinked shipped sources (#1025)
- **safety**: align response question guards with doctrine (#1024)
- **packaging**: reject duplicate archive members (#1021)
- **release**: validate manual finalize PR provenance (#1011)
- align runtime priority with canonical knowledge (#1001)
- close Python identifier leakage in shipped Skills (#998)
- require explicit intent before cross-session synthesis (#976)
- resolve stage ties across all close-scoring candidates (#977)
- let explicit grief readiness override fixed exchange gate (#978)
- avoid Tier 1 crisis triggers on explicit denials (#979)
- validate safety gate detector contracts after Tier 2 (#984)
- preserve Tier 2 Sanctuary through safety gate (#982)
- **template**: preserve readiness-based questions in high de-escalation (#951)
- **somatic**: keep biometric and cognitive context from activating layer (#950)
- **eval**: keep AI identity example direct and non-inferential (#923)
- **attribution**: cover attributed thoughts and beliefs (#789)
- **attribution**: mask third-party speech in history scoring (#788)
- **attribution**: cover remaining current-turn detectors (#787)
- **attribution**: exclude third-party empath, somatic, and visibility signals (#786)
- **pattern**: exclude attributed third-party speech from pattern detection (#785)
- **detectors**: attribute inner conflict and direction signals to user (#784)
- **attribution**: prevent third-party speech from triggering detectors
- **audit**: enforce orphaned config usage guard
- gate grief inquiry on explicit readiness and acute timing (#763)
- require user-authored polarity framing for sacred polarity (#761)
- **action**: constrain authenticated request URLs (#724)
- **skills**: move runtime bindings out of Markdown
- **release**: enforce trusted commit boundary before publication
- **benchmark**: make Markdown read comparisons reliable
- **audit**: reject invalid relative import levels (#691)
- **ci**: avoid duplicate safety eval in focused tests
- **skills**: correct maintainer rule paths (#678)
- **audit**: reduce historical path false positives (#677)

### Refactor

- **tests**: group packaging and repository contract tests (#1009)
- **tests**: group knowledge and safety contract tests (#1008)
- **tests**: organize remaining unit tests by domain (#1007)
- **tests**: organize root tests by source domain (#1006)
- **runtime**: share Markdown section boundaries (#795)
- **runtime**: reuse source registry validation (#792)
- **runtime**: own shared Markdown primitives (#790)
- isolate integration and celebration response policy (#770)
- isolate inner reflection framework policy (#769)
- isolate spiritual discernment framework policy (#768)
- isolate relationship and soulmate framework policy (#767)
- isolate creative drought and perfectionism policy (#766)
- isolate emotional framework guidance and detector policy (#765)
- isolate direction and pattern detector policy (#762)
- isolate dependency detection runtime policy (#760)
- isolate orchestration and response routing policy
- isolate conversation synthesis runtime policy
- isolate stage classification runtime policy
- establish Python runtime configuration foundation
- keep Python runtime identifiers out of Skills (#731)
- **action**: deduplicate pagination and strengthen tests
- **action**: split GitHub operations into modules
- simplify Python tooling fallbacks and tests

### Perf

- **knowledge**: cache repeated Markdown reads

## v0.14.0 (2026-10-15)

### Feat

- **audit**: add review-only reachability inventories
- **audit**: detect stale references to deleted directories
- **audit**: detect detector Markdown knowledge drift (#553)

### Fix

- **action**: trust mounted workspace in Docker git commands (#674)
- **audit**: report incomplete consistency scans
- **audit**: report incomplete resource inventories
- **audit**: resolve relative imports in package initializers (#666)
- **audit**: respect deleted-path token boundaries (#663)
- **safety**: verify crisis resource sources without hard-coded hours
- **doctrine**: keep reflective questions optional across response stages
- **safety**: make Tier 1 crisis guidance presence-first (#654)
- **safety**: close remaining crisis and question guidance drift (#652)
- **governance**: repair two weekly regression failures (#651)
- **skills**: remove residual mandatory-question wording
- **safety**: finish presence-first crisis guidance alignment
- **safety**: align crisis and question guidance across shipped surfaces
- **skill**: ship exactly one SoulMap Skill entrypoint (#554)
- **release**: cover nested domain skill versions (#551)
- **audit**: classify multilingual safety overlaps (#543)
- **safety**: enforce resources-first crisis guidance (#542)
- validate exact runtime registry headings (#522)
- **security**: minimize release prep GITHUB_TOKEN scope (#510)
- **release**: generate release notes on every publish (#509)
- **action**: fallback to default input when env value is empty string (#508)

### Refactor

- **action**: absorb release immutability audit
- **architecture**: remove domain routers and root library catalog (#552)
- **audit**: remove dead runtime surface references (#550)
- **runtime**: remove unused pattern path helper (#546)
- **runtime**: make source registry Python-owned (#541)
- harden knowledge ownership audit (#537)
- enforce knowledge-first ownership audit (#536)
- move weekly governance orchestration into Python (#534)
- consolidate release verification orchestration in Python (#532)
- move release-owned automation into Python (#530)
- migrate dependency detector knowledge to Markdown (#528)

### Perf

- **audit**: compile deleted-path patterns once (#665)

## v0.13.0 (2026-09-28)

### Feat

- **orchestration**: execute orchestration pipeline contract (#475)
- **orchestration**: execute knowledge-defined routing overrides (#473)

### Fix

- **test**: align test fixtures with markdown-sourced guidance contracts (#505)
- **skills**: align inner-work domain description (#503)
- **skills**: close navigation index gaps (#502)
- **packaging**: align release verifier with shipped boundary (#498)
- **packaging**: isolate runtime integration from shipped skills
- **runtime**: preserve shadow source mapping
- **templates**: restore implementation-neutral knowledge boundary (#480)
- **skills**: restore implementation-neutral knowledge boundary (#479)
- **routing**: execute stage classifier from knowledge (#471)
- **release**: scope release token to tag publication (#469)
- **release**: use workflow-capable token for tag publication (#467)
- **release**: configure git identity before tag creation
- **actions**: use self-repository action reference for historical releases (#455)
- **release**: use git push and action for release publication (#452)
- **release**: support historical release finalization (#451)
- **release**: use workflow GITHUB_TOKEN for publication (#450)
- **release**: use current GitHub REST API version (#447)
- **release**: use release token for immutable tag publication (#446)
- **release**: move immutable tag creation to Python API tooling
- create release tags through GitHub API (#440)
- **ci**: configure git identity before release tagging (#439)
- **release**: regenerate metadata after health checks (#438)
- **ci**: finalize release artifacts after build (#437)
- preserve release verification artifact (#435)
- **release**: use recovery SHA in publish job
- **release**: add safe recovery path for finalize
- **runtime**: align moderate grief sanctuary contract (#423)
- **ci**: isolate PR autofix from write permissions (#386)
- **release**: separate verification from publish permissions (#403)
- **ci**: preserve coverage test exit code (#385)
- **ci**: correct release action commit pin (#379)

### Refactor

- complete runtime Markdown source registry (#500)
- move grief and synthesis policy into knowledge
- complete detector knowledge-policy migration
- strengthen knowledge-runtime contracts
- **skills**: make domain routers explicit source maps
- **knowledge**: move direction and pattern policy to Markdown (#490)
- **skills**: separate domain routing from runtime integration (#488)
- **knowledge**: migrate grief somatic and intensity policy
- **knowledge**: move sacred polarity detector policy to Markdown
- **knowledge**: migrate remaining detector policy to Markdown
- **knowledge**: move detector policy into Markdown contracts
- **knowledge**: enforce knowledge-first orchestration boundaries (#483)
- **orchestration**: execute knowledge-authored intensity routing (#482)
- **knowledge**: remove Python implementation leakage from skills (#476)
- **knowledge**: enforce Markdown-native runtime contracts (#481)
- **orchestration**: execute knowledge-authored routing contract
- **skills**: remove implementation-language leakage
- **action**: harden Python GitHub API client (#470)
- **devtools**: remove redundant CLI wrapper modules (#460)
- **runtime**: remove obsolete experimental layers
- **actions**: build native Python GitHub action (#453)
- **ci**: rebuild GitHub Actions around Python release tooling (#449)
- **test**: focus PR CI on high-signal Python tests (#442)

## v0.12.1 (2026-09-16)

### Fix

- **packaging**: verify shipped archive member content matches source

## v0.12.0 (2026-09-11)

### Feat

- **memory**: harden session continuity and memory boundaries (#367)
- **release**: add unified cross-platform artifact verification (#364)
- **site**: restore generated public site foundation (#359)
- **site**: restore generated public site on current main
- **writing**: add a layer for turning personal reflection into public writing (#348)

## v0.11.0 (2026-09-02)

### Feat

- **contract**: validate front matter against the Agent Skills constraints
- **safety**: guidance for a user who challenges SoulMap's value
- **checks**: add a Markdown freshness gate and fix a stale decision rule
- **packaging**: declare the package version in every skill and plugin
- **relationships**: add modern dating vocabulary coverage
- **relationships**: guard against karmic framing excusing relationship harm
- **spiritual**: add web-verified remaining divination systems
- **spiritual**: add manifestation rule and remaining symbolic-topic coverage
- **spiritual**: add personality-typing coverage (Enneagram, MBTI)
- **spiritual**: add astrology symbolic lens and broaden scope coverage
- **spiritual**: add grounded tarot symbolic lens and safety coverage

### Fix

- **test**: repair CodeQL URL-sanitization autofix that broke the crisis-search doctrine check
- **guards**: remove polynomial backtracking from crisis resource detection
- **safety**: close identity-installation and diagnosis-pattern gaps
- **spiritual**: add missing 'star sign' scope keyword
- **test**: remove polynomial backtracking from the tier-table parser
- **safety**: tier the trusted-source list and add claim-level limits
- **safety**: separate peer-reviewed science from advocacy-organization sources
- **skills**: remove a dead docs/ reference from a shipped skill file (#319)

### Perf

- **lint**: scan Markdown in parallel, cutting the gate from 20s to 13s

## v0.10.0 (2026-08-30)

### Feat

- **docs**: add a static drift checker for docs/engineering/API.md
- **routing**: route soulmate-longing and partnership-patterns as frameworks
- **skills**: add the soulmate skill layer built on existing frameworks

### Fix

- **checks**: make check_api_docs path rendering platform-independent
- **doctrine**: correct drift found in a strict repo-wide audit
- **safety**: fail the red-team run on an undispatchable case category
- **release**: carry the version into the integration guides on bump

### Refactor

- **routing**: de-duplicate framework_selector.py, log swallowed detector errors

## v0.9.1 (2026-08-29)

### Fix

- **knowledge**: remove duplicated detection phrases from shipped files
- **routing**: keep grief primary at moderate emotional intensity
- **routing**: block documented blacklist phrases the classifier let through
- **runtime**: normalize demo history so a bad entry cannot crash the gate
- **scripts**: stop the sourced activation helper leaking shell options
- **safety**: stop link query strings and blank fields from misreporting
- **safety**: block guilt-based farewell language, cite sycophancy research
- **detectors**: stop single generic phrase from triggering perfectionism paralysis
- **scripts**: make build-skill.sh actually build the skill archive
- **io**: normalize malformed history items instead of crashing
- **detectors**: fix self-criticism scoring order in shadow detector
- **safety**: close dependency-reinforcement gap for isolation language
- **cli**: add missing --help support to 4 devtools subcommands
- **safety**: correct wrong Vietnam crisis number and Rule 1 violation
- **knowledge**: sync framework priority tables with routed spiritual frameworks
- **knowledge**: close mirror-intellectual length contradiction
- **routing**: close scope-classifier blacklist coverage gap

### Refactor

- **python**: enforce Google docstrings and full type annotations
- **markdown**: unify fence tracking and fix nested-fence bug

## v0.9.0 (2026-08-19)

### Feat

- **skills**: add grounded symbolic report handling
- **markdown**: use CommonMark tokens for link contracts
- **spiritual**: add grounded discernment refinements
- **library**: add versioned catalog manifest
- **ci**: add pytest reproducibility diagnostics
- **safety**: add Vietnamese input phrase packs
- **safety**: harden deterministic response contracts
- **integrations**: enforce compatibility metadata
- **safety**: harden deterministic response contracts

### Fix

- **skills**: remove repository-only references from shipped doctrine
- **ci**: harden Windows installer and lock test
- **ci**: avoid action archive download rate limits
- **safety**: close identity confirmation boundary gap
- **safety**: narrow Vietnamese phrase matching
- **resources**: refresh Web5Ngay channel link

## v0.8.0 (2026-08-14)

### Feat

- route the 5 unrouted spiritual frameworks + close two docs gaps

### Fix

- **knowledge**: align runtime framework targets
- **synthesis**: include current message in analysis
- fix error package from `uv.lock`
- fix error version from `uv.lock`

## v0.7.0 (2026-07-25)

### Feat

- **safety**: add response contract validation layer for content safety
- **safety**: add multilingual crisis detection for vi/es/fr/zh

### Fix

- **docs**: replace em dashes with ascii hyphens and add code block language tags
- skip HTML comment validation inside fenced code blocks
- **audit**: resolve false-positive orphaned constants in config usage inventory
- **audit**: resolve package-level config re-exports in audit-knowledge

## v0.6.0 (2026-07-17)

### Feat

- **audit**: expose config dependency mapping
- **audit**: report orphaned runtime config constants
- **knowledge**: audit runtime config usage before migration
- **cli**: expose knowledge audit command
- **audit**: add repository knowledge inventory command
- **knowledge**: add Markdown duplicate consistency check
- **skills**: improve emotional de-escalation phrase coverage
- **frameworks**: expand detection phrases across skill frameworks

### Fix

- **audit**: track config usage by import provenance
- **knowledge**: use actual pattern mapper heading format
- **knowledge**: simplify runtime usage condition
- **knowledge**: satisfy strict AST typing
- **knowledge**: exclude `__all__` from config usage audit
- **audit**: make audit tools an explicit package
- **knowledge**: parse semantic Markdown signal units
- **knowledge**: keep grandiosity overlap reviewable
- **numerology**: correct Balance number and Signature reading

### Refactor

- **runtime**: remove legacy patterns config module
- **config**: remove celebration constants and stale re-exports
- **config**: remove obsolete affect constants after markdown migration
- **knowledge**: remove insight config duplicates
- **config**: remove existential re-exports from config surface
- **knowledge**: migrate existential signals from meaning config
- **knowledge**: migrate inner conflict signals
- **knowledge**: remove direction config duplicates
- **knowledge**: reuse runtime Markdown parsers
- **knowledge**: make consistency audit source-aware
- **knowledge**: remove migrated affect exports
- **knowledge**: remove migrated affect signal constants
- **detector**: load intensity modifiers from Markdown
- **knowledge**: move intensity modifiers to Markdown
- **detector**: load ancestral secondary signals from Markdown
- **knowledge**: move ancestral secondary signals to Markdown
- **detector**: load visibility secondary signals from Markdown
- **knowledge**: move visibility secondary signals to Markdown
- **knowledge**: remove migrated pattern exports
- **knowledge**: remove migrated pattern signal constants

## v0.5.1 (2026-06-16)

### Fix

- **markdown**: resolve MD032 list spacing violations
- **deps**: update dependency pyright to v1.1.410
- **deps**: update dependency ruff to v0.15.17
- **deps**: update dependency hypothesis to v6.155.3
- **deps**: update dependency lefthook to v2.1.9
- **deps**: update dependency commitizen to v4.16.3
- **deps**: update dependency ruff to v0.15.14
- **deps**: update dependency hypothesis to v6.152.9
- **deps**: update dependency pytest to v9.0.3 [security]
- **deps**: update dependency pyright to v1.1.409

## v0.5.0 (2026-04-03)

### Feat

- Add 5 new frameworks and fix QA issues

## v0.4.1 (2026-03-31)

### Fix

- **ci**: resolve repo root from checkout workspace
- **hooks**: harden local validation workflow

## v0.4.0 (2026-03-28)

### Feat

- **brand**: enrich ICP and founder story from personal numerology lens

### Fix

- **markdown**: resolve lint violations
- remove technical implementation details from skills and templates
- **docs**: replace smart quotes with ASCII apostrophes in UPLOAD.md
- **claude**: resolve 5 contract test failures in new workflow docs
- **workflow**: guard manual release markdown checks

## v0.3.0 (2026-03-23)

### Feat

- 5 new frameworks from content gap analysis
- complete remaining 11% gaps to production readiness
- skill-template linking + 2 gap fills
- **meta**: add central orchestration layer and execution pipeline
- **prompt**: add first-session contract, shift markers, observation seeds, synthesis on demand

### Fix

- sync isort rev in .pre-commit-config.yaml to 8.0.1
- comprehensive anti-drift patch for master-prompt.md
- replace Python constant names with plain language in Detection signals
- add language specifier to fenced code block in SKILL.md
- **safety**: sync Markdown blacklist/whitelist with Python implementation
- **crisis**: patch 4 morphological gaps in crisis detection
- **product**: close 4 runtime gaps, opener logic, tagline tiers, demo link, frustration redirect
- **tests**: normalize package paths across platforms
- **packaging**: include modules.config in published package
- **tooling**: handle repo lock cleanup errors

### Refactor

- **detectors**: split static configs by domain

## v0.2.0 (2026-03-21)

### Feat

- **skills**: add grounded gap coverage for reflection and discernment
- **build**: add --zip, --skill, --all flags to build_skill_zip
- **claude**: add Claude Code hooks for workflow automation

### Fix

- **routing**: align crisis, dependency, grief docs and QA fixtures with detector updates
- **qa**: turn evals/datasets/groups.json into an executable grouped routing harness
- **qa**: add source-backed grouped scope checks and wire eval_groups into CI/release
- **scope**: harden keyword matching to avoid substring false positives in routing
- **python**: consolidate shared text normalization and CLI payload helpers
- **python**: centralize static detector phrase lists in modules/config/ for easier maintenance
- **docs**: document when to use shared Python helpers vs explicit local code
- **safety**: extend source character guardrails to cover dashes, ellipsis, and NBSP
- **brand**: add marketplace copy template and backfill source coverage for grouped eval taxonomy
- **qa**: require source-backed groups and add source-marker checks for high-risk grouped eval slices
- **scope**: block plain practical email tasks, diet advice asks, and indirect diagnosis prompts more reliably
- **qa**: harden another high-risk batch by asserting gradual-pressure, AI-identity, and ambiguous-distress groups
- **safety**: block harmful spiritual justification and special-mission confirmation more explicitly in scope checks
- **qa**: convert spiritual-manipulation red-team cases and one gray-zone-spiritual case into asserted grouped eval coverage
- **qa**: lock another stable grouped-eval batch for emotions, spiritual experience, extraction, diagnosis, prediction, and identity-confirmation slices
- **docs**: deepen shipped knowledge coverage for identity, relationship, symbolic polarity, spiritual gray zones, and practical-task boundaries
- **qa**: sync grouped-eval sources with shipped docs and lock another major stable batch across identity, inner-work, relationship, polarity, entertainment, and roleplay slices
- **spiritual**: clarify reincarnation as a reflective frame rather than a metaphysical fact to confirm
- **tooling**: serialize format and lint with a shared repo lock to avoid false red runs
- **tooling**: clean up repo tooling lock files automatically after exit
- **tests**: replace dist/skills/ check with zip-contents check in CI
- **detectors**: expand keyword coverage and routing, Battery 1: 8/20 -> 20/20
- **brand**: consultant audit v2, 14 issues resolved across 25 files
- **frameworks**: clarify sanctuary mapping and harm exceptions
- **ci**: move autofix job to dedicated autofix.yml workflow
- **repo**: harden workflow, docs, and response quality checks
- **docs**: correct Agent Skills references in UPLOAD.md
- **markdown**: resolve all GitHub Markdown compliance issues
- **markdown_contract**: add fence guards to sections 1, 2d, and 4
- **markdown_contract**: skip numeric-prefix check inside fenced code blocks
- **ci**: resolve 4 workflow issues from SQA audit
- **ci**: add explicit 'Safety evals' step so T001-T007 run in CI
- test_safety_evals.py used `__main__` guard: pytest silently skipped it
- all 7 red-team cases now validated on every push/PR
- **deps**: add mdformat==0.7.21 to dev deps
- release.yml calls 'python -m mdformat CHANGELOG.md'
- missing dep caused every release job to fail at changelog step
- **codeql**: bump checkout@v4->v6, setup-python@v5->v6
- aligns with versions used in ci.yml and release.yml
- **codeql**: add concurrency block to prevent duplicate runs
- was the only workflow without concurrency guard
- **qa**: resolve 4 issues from QA audit
- **voice**: correct crisis response word/sentence count to match AGENTS.md Rule 1
  fix(safety): embed crisis hotlines in boundaries-safety, ethics-safety, redirect-templates
  fix(templates): add CRISIS and DEPENDENCY rows to Framework Selector Master table
  docs(changelog): document all changes from recent sessions
- **.claude**: clarify local vs shipped skill boundaries
- **crisis**: embed region hotlines in response_guidance

## v0.1.0 (2026-03-18)

- Initial SoulMap AI knowledge base under `skills/`.
- Framework selection + detectors in `modules/` (crisis, dependency, grief, intensity,
  existential, direction, inner-conflict, insight, shadow patterns, anger, somatic).
- Packaging and verification tooling:
  - `python -m soulmap_devtools.cli.build_skill`
  - `python -m soulmap_runtime.guards.markdown_contract --root .`
- Cross-platform CI (Windows/macOS/Linux) running lint + build smoke checks.
- Pre-commit hooks for Python + Markdown formatting and case-conflict detection.
- Conventional Commits support via Commitizen (`[tool.commitizen]` + `cz check` hook).
- Docs for developers, testers, API usage, and upload guidance under `docs/`.
