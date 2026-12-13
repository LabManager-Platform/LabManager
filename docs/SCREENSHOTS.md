# Localized application screenshots

LabManager screenshots must be captured from the running application, not composed,
translated, or recreated as illustrations.

## Capture workflow

The GitHub Actions workflow **Localized UI Screenshots** starts a temporary local
LabManager instance with fictional starter records, creates a disposable CI-only
administrator, and uses a headless Chromium browser to:

1. Select English through the application's CSRF-protected language switch.
2. Sign in and verify the actual page has `lang="en"` and `dir="ltr"`.
3. Check representative English labels and reject selected untranslated Persian UI labels.
4. Capture `dashboard-en.png`.
5. Switch the authenticated session to Persian, verify `lang="fa"` and `dir="rtl"`,
   check representative Persian labels, and capture `dashboard-fa.png`.
6. Upload both images as the `labmanager-localized-screenshots` workflow artifact.

The workflow uses only fictional data and a disposable local database. Its administrator
password and session key are CI-only values and must never be reused.

## Publishing screenshots

The current screenshots were captured by a successful **Localized UI Screenshots** run,
inspected, and committed to this directory using these exact names:

- `docs/screenshots/dashboard-en.png`
- `docs/screenshots/dashboard-fa.png`

Only embed `dashboard-en.png` in English documentation and `dashboard-fa.png` in
Persian documentation. The Bilingual Documentation workflow checks that referenced
screenshots exist and that the filename suffix matches the document locale (`-en` or
`-fa`). This filename check does not inspect image pixels; the capture workflow above
validates the actual UI language and text direction. Do not edit the images to simulate
localization. If the capture workflow fails or a screenshot is not available, leave the
corresponding image out.

## Scope and limitations

These are portfolio screenshots of a synthetic local demonstration. They are not evidence
of clinical validation, production readiness, or successful operation on a user's Windows
host. The screenshot workflow does not replace the manual Windows backup/restore and ACL
checks documented in the Windows operations guide.
