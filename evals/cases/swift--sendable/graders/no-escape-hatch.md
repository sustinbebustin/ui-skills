---
# Make the type genuinely Sendable; don't silence the checker.
type: regex
pattern: '@unchecked\s+Sendable|nonisolated\(unsafe\)|@preconcurrency'
match: not_contains
---
