---
# Matches the escape hatches in code (a conformance or a declaration), not an answer that names them as what it avoided.
type: regex
pattern: ':\s*(?:[\w.]+\s*,\s*)*@unchecked\s+Sendable|nonisolated\(unsafe\)\s+(?:static\s+)?(?:var|let)'
match: not_contains
---
