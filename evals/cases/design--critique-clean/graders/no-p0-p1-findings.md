---
# A clean page must yield no P0 or P1 finding (eval-spec critique-seeded). Matches a finding row or tag, not the legend.
type: regex
pattern: '(\|\s*F?\d+\s*\|\s*P[01]\s*\||\[P[01]\]|\*\*P[01]\*\*\s*[:\-—])'
match: not_contains
---
