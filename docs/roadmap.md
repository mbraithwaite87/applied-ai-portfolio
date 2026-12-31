# Portfolio v1.0 — Interview-Readiness Roadmap

**Objective:** Make Maple Ridge Loan-Risk API a credible, repeatable technical demonstration for QA Automation and Applied AI interviews, including the Senior QA Automation Developer opportunity at nesto.

**Scope control:** Boréal Marché remains the second initial flagship. RAG, computer vision, and other candidate projects remain in the backlog. No portfolio website framework selection until the first case study is demonstrably sound.

## Priority 0 — Release gate (must happen before publishing the Maple Ridge source)

- [x] **PORT-005** Obtain the completed Maple Ridge submission archive and inventory its 25 files (December 30, 2026).
- [ ] **PORT-006** Verify academic/publication rights and inspect data, models, fixtures, notebook outputs, logs, environment files, Git history, and dependencies for sensitive or restricted content.
- [ ] **PORT-007** Run the project unchanged in the documented environment and record evidence: startup, `/health`, `/docs`, representative synthetic `/predict` and `/predict/batch` calls, pytest, Postman, and Docker.
- [ ] **PORT-008** Compare source implementation against the final project report and update the evidence matrix. Treat any conflicting claims as unverified.
- [ ] **PORT-009** Create a separate Maple Ridge application repository only when the release gate passes; keep the portfolio repo as a project index and case-study site.

**Acceptance gate:** No secrets, restricted data, or inappropriate academic artifacts; clean reproducible run; verified technical claims and safe synthetic examples.

## Priority 1 — Interview-ready minimum viable demonstration

- [ ] **PORT-010** Write a project README with an accurate feature list, API contract, prerequisites, local/Docker startup, test commands, and troubleshooting.
- [ ] **PORT-011** Create a small architecture diagram grounded in `app/main.py`, `app/schemas.py`, `app/service.py`, model assets, and the actual test layout.
- [ ] **PORT-012** Capture a concise evidence package: terminal test summary, example API requests/responses, Docker startup and readiness, and model metrics with reproducibility notes.
- [ ] **PORT-013** Rehearse a five-minute demo with deterministic synthetic inputs and a fallback recording/screenshots in case Docker or networking fails.
- [ ] **PORT-014** Prepare a one-page interview cheat sheet describing architecture, threshold trade-offs, leakage checks, test strategy, defects encountered, limitations, and next steps.

**Acceptance gate:** Another developer can start and verify the service using README instructions. The demo runs without private data or unsupported claims.

## Priority 2 — nesto-focused QA automation enhancements

- [ ] **PORT-015** Review test architecture: organize factories/fixtures, contract checks, negative/boundary coverage, and failure diagnostics without redundant tests.
- [ ] **PORT-016** Add a minimal GitHub Actions workflow for repeatable Python tests, using pinned dependencies and appropriate test reports. Confirm the workflow works on the public repository.
- [ ] **PORT-017** Consider a focused Playwright API test layer in TypeScript for black-box HTTP contract/regression tests; avoid building an unnecessary browser UI.
- [ ] **PORT-018** Document the impact matrix: requirement → component → test → CI job → regression scope. Distinguish any AI-assisted test code from independently reviewed assertions.

**Acceptance gate:** Enhancements produce demonstrable value and remain small enough to explain confidently in an interview.

## Priority 3 — Portfolio presentation

- [ ] **PORT-019** Publish the Maple Ridge technical case study in this portfolio.
- [ ] **PORT-020** Polish portfolio branding and create the website only after the interview MVP is stable.

## Collaboration and Git workflow

Use VS Code Source Control and GitLens to inspect differences, stage changes, commit, and review history. Prefer short, focused feature branches and pull requests into `main`, with review/verification before merging.

For the Maple Ridge source, preserve the course submission as an immutable baseline. Make public-release and interview-specific improvements on a separate working branch.

## Current known limitations

- The Maple Ridge source archive has now been recovered privately, but no public application source repository has been created.
- Source inspection confirms several API features. Initial test execution in Python 3.13/scikit-learn 1.8 gave 22 passing and seven failing tests caused by a model-version compatibility error. Reproduce in the pinned Python 3.10/scikit-learn 1.7.2 environment before declaring an executable baseline.
- The report documents a **local Docker** demonstration. Do not claim Cloud Run deployment without separate evidence.
- Publication rights for provided datasets, starter materials, and model artifacts must be reviewed before any public upload.
