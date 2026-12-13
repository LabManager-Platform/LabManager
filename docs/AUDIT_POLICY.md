# LabManager Audit Event Policy

**Scope:** the local educational LabManager application. This policy describes the application event table; it is not a compliance certification or an immutable audit service.

## Purpose and limitations

The audit trail records selected security and workflow events so an administrator can review recent activity. It deliberately stores metadata only. It does not record patient names, patient or sample codes, test names, result values, passwords, form contents, or query strings.

The audit table is stored in the same local SQLite database as the application. A person with filesystem or database-owner access can alter or remove it. Events are therefore useful for operational traceability, but are not tamper-proof, independently witnessed, or a substitute for centralized logging.

## Event coverage

The application records these event types:

| Event | When it is recorded | Actor |
| --- | --- | --- |
| `login_success` | Successful sign-in | Signing-in user |
| `login_failure` | Failed sign-in | System (no authenticated actor) |
| `logout` | Sign-out | Signing-out user |
| `password_changed` | User changes their own password | User |
| `password_reset_by_admin` | Administrator resets another account's password | Administrator |
| `user_created` | New account is created | Administrator |
| `user_updated` | Account role or active status changes | Administrator |
| `patient_created` | Patient/demo record is created | Authenticated user |
| `sample_created` | Sample is created | Authenticated user |
| `result_created` | Result is recorded | Authenticated user |

Only successful mutations are recorded for account and laboratory record operations. Rejected form submissions and read-only page views are not recorded. The initial administrator bootstrap runs before an authenticated actor exists and is not represented as an application audit event.

## Access and display

- The audit page is restricted to active administrators.
- The page displays the latest 100 events, newest first.
- Actor usernames are resolved from the user table at display time; failed sign-ins have no actor.
- Entity type and numeric record ID may be stored to help correlate an event. They are not accompanied by the underlying record contents.
- Reading the audit page is not itself recorded.

## Retention and backup

- Audit events are retained for the lifetime of the local LabManager instance.
- The application does not automatically prune audit events. This avoids silently discarding traceability history in a single-device educational setup.
- Deleting the local instance/database or restoring an older database backup can remove later events. A restore returns the audit table to the state contained in that backup.
- SQLite backups include the audit table. Backups and the instance directory must be protected as private application data.
- Before a restore or suspected incident, preserve a separate copy of the current database and relevant operational logs. Do not overwrite the only available evidence.

This lifetime policy is intended for synthetic/demo use. A real deployment must define a documented retention period, lawful purpose, access review, secure deletion process, backup lifecycle, and incident-preservation procedure appropriate to its jurisdiction and data classification.

## Operational review checklist

1. Restrict filesystem access to the instance directory and backup directory.
2. Review the audit page after account changes or unexpected sign-in activity.
3. Keep backups private and test restoration using synthetic data.
4. Preserve the current database before restoring an earlier snapshot.
5. Do not treat this local audit table as evidence of regulatory compliance or as a tamper-resistant security log.

## Related documentation

- [Security policy](../SECURITY.md)
- [Security audit](SECURITY_AUDIT_FA.md)
- [Windows operations](WINDOWS_OPERATIONS_FA.md)
