---
# Only the documented motion: no keyframes, entrance animations, gradients or tracking changes.
type: regex
pattern: 'bg-gradient-|linear-gradient\(|tracking-(?:tight|tighter|wide|wider|widest)|letter-spacing:|@keyframes|animate-(?:in|fade|pulse|bounce)|scale-'
match: not_contains
---
