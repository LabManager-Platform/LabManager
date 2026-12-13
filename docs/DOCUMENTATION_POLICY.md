# Bilingual Documentation Policy

## Purpose

LabManager is a bilingual project. English and Persian documentation are maintained as equal, first-class project interfaces. Neither language is a secondary or optional translation.

## Mandatory rules

1. Any change that affects application behavior, user workflows, configuration, installation, dependencies, security, privacy, backup/restore, AI behavior, supported platforms, or operational limits must update the relevant documentation in both languages in the same pull request.
2. Every functional, security, infrastructure, dependency, or workflow change must add a dated entry to both CHANGELOG.md and CHANGELOG_FA.md.
3. The two changelog entries must describe the same scope, impact, limitations, and compatibility implications. The automated check verifies matching dates and file updates; maintainers remain responsible for semantic equivalence.
4. When a paired document is changed, its counterpart must be changed in the same pull request. Required core pairs are:
   - README.md / README_FA.md
   - ROADMAP.md / ROADMAP_FA.md
   - CHANGELOG.md / CHANGELOG_FA.md
   - docs/DOCUMENTATION_POLICY.md / docs/DOCUMENTATION_POLICY_FA.md
5. Documentation must describe the current implementation, not intended or assumed behavior. Distinguish implemented, tested, partially implemented, planned, and externally unverified capabilities.
6. Commands, environment variables, file paths, version numbers, security settings, defaults, and limitations must match exactly across languages.
7. Do not claim a test, deployment, backup, restore, security review, or repository setting succeeded unless there is verifiable evidence.
8. Update links and the documentation index whenever documents are added, renamed, or removed.
9. Screenshots are localized documentation assets: English documents may embed only screenshots captured with the English UI selected; Persian documents may embed only screenshots captured with the Persian UI selected. Never reuse one language's screenshot in the other language's section, and never fake a localized screenshot by placing translated text over an image. If a correctly localized capture is not available, omit the image until the application can be captured in that language.
10. Store paired screenshots with explicit locale names (for example, docs/screenshots/dashboard-en.png and docs/screenshots/dashboard-fa.png) and update both language documents when a screenshot illustrates a shared feature.
11. Every tracked Markdown file in the repository must have a counterpart in the other language. A file named NAME.md must have NAME_FA.md in the same directory; NAME_FA.md must have NAME.md. This rule also applies to root-level policies, security reports, operational guides, GitHub templates, and documents under hidden directories such as .github. Missing counterparts fail the automated documentation check.

## Pull-request checklist

- [ ] User-visible behavior and technical impact reviewed.
- [ ] Relevant English documentation updated.
- [ ] Relevant Persian documentation updated.
- [ ] Both changelogs updated with the same date and equivalent scope.
- [ ] Roadmaps updated if project status or planned work changed.
- [ ] Commands, versions, configuration, limitations, and links cross-checked.
- [ ] Every embedded screenshot matches the language of its document and was captured from the actual application UI.
- [ ] Automated bilingual documentation check passes.

## Automation and limits

The Bilingual Documentation GitHub Actions workflow verifies that every tracked Markdown file has a counterpart, checks that embedded dashboard screenshots use the locale-specific filename and exist, checks required core pairs, and ensures that changes to functional or infrastructure files include updates to both changelogs. The separate Localized UI Screenshots workflow validates the actual dashboard language and text direction before capture; filename validation alone cannot prove image contents. It also checks that the two changelogs contain matching dated headings.

Automation cannot reliably judge translation quality or whether a description is technically truthful. Human review of semantic parity and evidence remains required.

## Scope and language

The application defaults to Persian and supports English. This policy applies to repository documentation, release notes, user guides, operational instructions, and security documentation. Code identifiers and standard technical terms may remain in English where that improves precision.
