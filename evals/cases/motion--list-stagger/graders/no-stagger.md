---
type: regex
pattern: 'nth-(?:child|of-type)\([^)]*\)[^{]*\{[^}]*(?:animation|transition)-delay|(?:animation|transition)-delay:\s*calc\(|--(?:i|index|delay|stagger)\s*:'
flags: i
match: not_contains
---
