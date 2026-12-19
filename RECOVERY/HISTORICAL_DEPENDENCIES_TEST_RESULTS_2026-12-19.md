# Historical dependency recovery — 2026-12-19

## Located source archives

Recovered from the project Library, `/F1_Management_Game/Dev/`:
- V40 physics package
- V41 engine reliability/integrated physics package
- V50 race-field package
- V51 driver AI package
- V53 official driver roster package

The V53 archive includes the V40/V41/V50/V51 source modules, the V52 race-field AI bridge required by V53, the V53 roster module and CSV, and focused regression tests.

## Fresh test execution

| Test scope | Result |
|---|---:|
| V40/V41/V50/V51/V53 targeted dependency tests | 68 passed, 0 failed |
| Broader available V53 package suite (excluding the expensive V48 integration test) | 182 passed, 0 failed |
| Complete unfiltered suite | Timed out; no pass claimed |

## Integrity and scope

- Original archived sources were extracted; no replacement implementations were fabricated.
- No frozen sporting rules, scoring, or coefficients were changed.
- V86–V89 integration has not yet been revalidated against these recovered sources.
- The recovered source payloads are currently in the project Library. The binary source archive and extracted modules are not yet mirrored as GitHub repository blobs; this report does not claim otherwise.
