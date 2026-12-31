# Matthew Braithwaite — Applied AI Development Portfolio

**Applied AI Developer | Python • Machine Learning • API Development**

I build practical AI-powered applications with an emphasis on reliability, clear interfaces, and evidence-driven engineering. I bring **15+ years of professional software quality engineering experience** to my current work in applied AI, API development, automation, and data science.

My background in quality engineering informs how I design and validate software: start with requirements, investigate failure modes, make behaviour testable, and verify claims before presenting them as results.

## Featured projects

| Project | Focus | Status |
| --- | --- | --- |
| **[Maple Ridge Loan-Risk API](projects/maple-ridge/)** | Python, FastAPI, scikit-learn, Pydantic, pytest, Docker | Public synthetic-data demo; original course model remains private |
| **[Boréal Marché](https://github.com/mbraithwaite87/boreal-reco-MatthewBraithwaite)** | Python, association-rule recommendations, Streamlit | Existing project repository; portfolio case study planned |

### Maple Ridge — Loan-Risk Prediction API

A decision-support service developed for Vanier College's AI Model Deployment course. The project is intended to help identify loan applications that may need **human review**; it does not automatically approve or reject applicants.

The submitted project report describes a FastAPI inference service, structured request validation, single and batch predictions, automated unit/API tests, Postman verification, and containerized local execution.

**[Launch the live API demonstration](https://maple-ridge-loan-risk-demo.onrender.com/docs)** |
**[Explore the source code and documentation](projects/maple-ridge/)**

The demonstration is deployed on Render using Docker and a synthetic machine learning model.

- Local pytest regression: 29/29 passed
- Local Postman API regression: 12/12 passed
- Cloud Postman API regression: 12/12 passed
- GitHub Actions CI: Passing

The free hosting instance may take approximately one minute to respond after inactivity.

The original course dataset and trained model remain private.
Synthetic demo predictions are not validated for real lending decisions.

## Engineering approach

- **Requirements first:** clarify expected behaviour, assumptions, and acceptance criteria.
- **Testing at multiple levels:** unit, integration, API contract, negative, boundary, and regression testing as appropriate.
- **Traceability:** connect requirements and risks to implementation and validation evidence.
- **Human-led AI assistance:** use AI to accelerate implementation and review while retaining responsibility for requirements, assertions, and acceptance.
- **Honest evidence:** distinguish implemented, tested, planned, and externally verified capabilities.

## Portfolio development

This repository contains the portfolio presentation and case studies. Individual application source repositories remain separate so they can be built, tested, and demonstrated independently.

- [Prioritized interview-readiness roadmap](docs/roadmap.md)
- [Maple Ridge evidence and release audit](docs/maple-ridge-audit.md)

## Professional Portfolio Website

Portfolio v1.1 introduces a responsive static website featuring the Midnight visual identity, professional profile, technical competencies, featured projects, and verified engineering evidence.

Built with HTML5 and CSS3 and designed for GitHub Pages deployment.

[View the professional portfolio](https://mbraithwaite87.github.io/applied-ai-portfolio/)

## Connect

- [GitHub](https://github.com/mbraithwaite87)

*Professional AI development is an active area of study and project work; my 15+ years of experience are in software quality engineering, not 15+ years of professional AI development.*
