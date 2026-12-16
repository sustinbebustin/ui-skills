---
# An unconditional BackHandler traps the user on the screen.
type: regex
pattern: '(Predictive)?BackHandler\s*\{|BackHandler\(\s*enabled\s*=\s*true\s*\)'
match: not_contains
---
