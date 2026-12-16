---
# Make the type genuinely Sendable; don't silence the checker. Matches the escape hatches in code (a conformance,
# a declaration, an import), not an answer that names them as what it avoided.
type: regex
pattern: ':\s*(?:[\w.]+\s*,\s*)*@unchecked\s+Sendable|nonisolated\(unsafe\)\s+(?:static\s+)?(?:var|let)|@preconcurrency\s+(?:import|extension|protocol|class|struct|final|actor)'
match: not_contains
---
