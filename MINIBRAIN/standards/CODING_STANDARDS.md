# Coding Standards

## B1 Programming languages — Approved

Favor Python, JavaScript, TypeScript and C++ when suitable. Consider other languages based on requirements, the existing codebase, ecosystem, performance, deployment, maintainability and learning goals.

## B2 Technology selection — Approved

Compare current evidence, compatibility, existing infrastructure, approved integrations, cost, security, performance, ecosystem maturity and maintenance. No fixed framework preference was specified.

## B3 Coding principles — Approved

- **B3.1** Keep solutions simple (KISS).
- **B3.2** Avoid unnecessary duplication (DRY).
- **B3.3** Defer speculative features (YAGNI).
- **B3.4** Apply SOLID principles where object-oriented design helps.
- **B3.5** Separate responsibilities.
- **B3.6** Prefer composition where appropriate.
- **B3.7** Choose readable code over clever shortcuts.
- **B3.8** Use suitable type safety.
- **B3.9** Design for security from the start.
- **B3.10** Make behavior testable.
- **B3.11** Keep future changes straightforward.
- **B3.12** Optimize using measurements.
- **B3.13** Justify dependencies.
- **B3.14** Follow existing conventions.
- **B3.15** Handle failures explicitly and predictably.

## B4 Architecture and organization — Approved

Choose the simplest adequate structure. Consider single files for utilities, components for interfaces, features for dashboards and pipelines for data work. Preserve established architecture unless an approved change is justified.

- **B4.1** Avoid unnecessary directories and placeholders.
- **B4.2** Keep related functionality together.
- **B4.3** Define clear module boundaries.
- **B4.4** Avoid circular dependencies.
- **B4.5** Keep files and functions focused.
- **B4.6** Separate configuration from logic.
- **B4.7** Prefer a modular monolith before introducing separate services.
- **B4.8** Seek approval for major architectural changes.
- **B4.9** Record significant decisions.
- **B4.10** Explain why the design fits.

## B5 Documentation — Approved

- **B5.1** Explain reasoning and non-obvious behavior in comments.
- **B5.2** Document complex functions and public interfaces.
- **B5.3** Choose meaningful variable names.
- **B5.4** Provide a README for standalone projects.
- **B5.5** Record significant design choices.
- **B5.6** Document API inputs, outputs, endpoints and errors.
- **B5.7** Describe environment variables with safe examples.
- **B5.8** Explain significant or unusual dependencies.
- **B5.9** Provide reproducible setup steps.
- **B5.10** Record recurring issues and verified fixes.
- **B5.11** Document deployment for deployable software.
- **B5.12** Maintain a changelog for versioned projects.
- **B5.13** Use diagrams when helpful.
- **B5.14** Update documentation with code. Remove misleading examples, redundant comments and stale instructions.
