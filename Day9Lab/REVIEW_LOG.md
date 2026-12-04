# Review Log — Ticket Service Edge Cases

Scope: edge-case review of the ticket service in `src/ticket_service/`.
This log records the suggestions, decisions, and reasons only; no service
behavior is changed by it.

Last updated: 2026-12-04

## Accepted

### 1. Validate non-string `query` at the service boundary

- **Suggestion:** `list_tickets` calls `query.strip()` directly, so a non-string `query` raises `AttributeError` instead of a domain error, unlike `title`, `description`, and `assignee`.
- **Decision:** Accept
- **Reason:** Validate non-string query at the service boundary and raise `TicketValidationError`.

### 2. Add boundary tests for title and description length

- **Suggestion:** The limits are `> 200` and `> 2000`, so exactly 200/2,000 characters are valid, but only 201/2,001 are tested; a refactor to `>=` would pass the suite.
- **Decision:** Accept
- **Reason:** Add boundary tests for exactly 200/201 title characters and 2,000/2,001 description characters.

### 3. Add a test for missing-ticket precedence

- **Suggestion:** `update_ticket_status` loads the ticket before coercing `new_status`, so a missing id wins over an invalid status, but no test documents that order.
- **Decision:** Accept
- **Reason:** Add a test documenting that a missing ticket takes precedence over an invalid status.

## Rejected

### 4. Idempotent same-status updates

- **Suggestion:** Make `open → open` a tolerated no-op instead of raising `InvalidStatusTransitionError`.
- **Decision:** Reject
- **Reason:** Same-status updates remain invalid, as agreed.

### 5. Reopening `CLOSED` tickets

- **Suggestion:** Add a transition from `CLOSED` back to `OPEN`.
- **Decision:** Reject
- **Reason:** `CLOSED` remains terminal, as agreed.

### 6. Filtering for unassigned tickets

- **Suggestion:** Support listing tickets where `assignee is None`; currently `assignee=None` means "no filter" and `""` is rejected.
- **Decision:** Reject
- **Reason:** Do not add unassigned-ticket filtering; it expands the agreed interface.

### 7. Case-insensitive assignee matching

- **Suggestion:** Make the `assignee` filter case-insensitive so `"Ada"` matches `"ada"`.
- **Decision:** Reject
- **Reason:** Keep assignee matching exact and case-sensitive.

### 8. Implicit normalization of status and priority strings

- **Suggestion:** Accept values like `"Open"` or `" open "` by trimming or case-folding in `_coerce_status`/`_coerce_priority`.
- **Decision:** Reject
- **Reason:** Require canonical status and priority strings; do not normalize implicitly.

### 9. Multi-status filtering

- **Suggestion:** Allow `list_tickets` to filter by several statuses at once (e.g., "open or in_progress").
- **Decision:** Reject
- **Reason:** Do not add multi-status filtering; it is outside the agreed plan.

### 10. Guarding `repo.save()` against inserting unknown tickets

- **Suggestion:** Make `InMemoryTicketRepository.save` reject ids that were never added, since it currently upserts and could bypass `create_ticket` validation.
- **Decision:** Reject
- **Reason:** Keep save as a storage primitive; service creation performs validation.

### 11. Fallback for unexpected status values

- **Suggestion:** Use `ALLOWED_TRANSITIONS.get(ticket.status, frozenset())` so corrupt status data raises a transition error instead of `KeyError`.
- **Decision:** Reject
- **Reason:** Let unexpected status values surface as corrupt data rather than masking them.

### 12. Enforcing invariants inside `Ticket`

- **Suggestion:** Add `__post_init__` validation to `Ticket` so direct construction cannot bypass service validation.
- **Decision:** Reject
- **Reason:** Keep validation at the service boundary; do not duplicate it in `Ticket`.

### 13. Filtering ambiguous Unicode in titles

- **Suggestion:** Reject titles made only of invisible or zero-width characters, which `.strip()` leaves non-empty.
- **Decision:** Reject
- **Reason:** Do not add ambiguous Unicode filtering to title validation.

### 14. Monotonic timestamp machinery

- **Suggestion:** Guarantee `updated_at >= created_at` with a monotonic clock or clamping, since equal or backward system-clock values are possible.
- **Decision:** Reject
- **Reason:** Do not add monotonic timestamp machinery; the in-memory scope and controlled-clock tests are sufficient.

### 15. Concurrency controls for status updates

- **Suggestion:** Protect the read-modify-write in `update_ticket_status` with locking or a version field to prevent lost updates.
- **Decision:** Reject
- **Reason:** Do not add concurrency controls; there is no concurrency contract in scope.

### 16. UUID collision checks

- **Suggestion:** Detect duplicate ids before `add`/`save` overwrites an existing ticket.
- **Decision:** Reject
- **Reason:** Do not add UUID collision checks; the risk does not justify added complexity.

### 17. Forbidding duplicate titles

- **Suggestion:** Enforce unique ticket titles.
- **Decision:** Reject
- **Reason:** Allow duplicate titles; tickets are identified by ID.

### 18. Pagination and retention controls

- **Suggestion:** Bound the in-memory store with pagination and retention policies.
- **Decision:** Reject
- **Reason:** Do not add pagination or retention controls to the in-memory service.

## Summary

| # | Suggestion | Decision |
|---|---|---|
| 1 | Validate non-string `query` | Accept |
| 2 | Title/description boundary tests | Accept |
| 3 | Missing-ticket precedence test | Accept |
| 4 | Idempotent same-status updates | Reject |
| 5 | Reopen `CLOSED` tickets | Reject |
| 6 | Unassigned-ticket filtering | Reject |
| 7 | Case-insensitive assignee matching | Reject |
| 8 | Implicit status/priority normalization | Reject |
| 9 | Multi-status filtering | Reject |
| 10 | Guard `save()` against unknown tickets | Reject |
| 11 | Fallback for unexpected status values | Reject |
| 12 | Invariants inside `Ticket` | Reject |
| 13 | Unicode filtering for titles | Reject |
| 14 | Monotonic timestamps | Reject |
| 15 | Concurrency controls | Reject |
| 16 | UUID collision checks | Reject |
| 17 | Unique titles | Reject |
| 18 | Pagination and retention | Reject |
