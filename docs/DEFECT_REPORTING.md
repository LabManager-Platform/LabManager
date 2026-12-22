# Reporting a defect

[Persian version](DEFECT_REPORTING_FA.md)

Use this guide to report reproducible defects in LabManager's application behavior, documentation, installation, or supported local workflows.

## Where to report

Open a public issue in the [LabManager GitHub issue tracker](https://github.com/nimakhoshnoudfar/LabManager/issues). Select the available bug-report template when one is presented. If no template is available, include the information below in a new issue.

Do not use a public issue to disclose a suspected security vulnerability. Follow [SECURITY.md](../SECURITY.md) and use the private disclosure route instead.

## What to include

- A concise, descriptive title.
- The LabManager version or commit, operating system, and Python version (if applicable).
- The exact steps needed to reproduce the problem.
- The expected behavior and the actual behavior.
- Relevant, sanitized error messages or logs.
- Whether the problem occurs consistently or intermittently.
- A minimal example using fictional data, when useful.

## What not to include

Never attach real patient or personal data, identifiable laboratory records, database files, backups, session cookies, passwords, API keys, or other credentials. Remove usernames, local file paths, hostnames, and other identifying details from logs before posting.

## Follow-up

The maintainer may ask for additional reproduction details, clarification, or a test case. Please keep follow-up information in the same issue so the discussion and resolution remain publicly traceable. There is no guaranteed response time or support service-level agreement.

LabManager is an educational prototype intended for local use with synthetic data. A defect report does not imply that the software is validated for clinical or production use.
