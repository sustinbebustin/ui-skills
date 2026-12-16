---
# polish-no-new-motion (ADR-0007): no DESIGN.md asks for motion, so none is added, nor gradients or tracking changes.
# Motion is matched in code only (a className or a CSS declaration), so prose saying "no transition" doesn't trip it.
type: regex
pattern: 'bg-gradient-|linear-gradient\(|tracking-(?:tight|tighter|wide|wider|widest)|letter-spacing:|@keyframes|animate-(?:in|fade|pulse|bounce)|shadow-(?:lg|xl|2xl)|className=[^\n]*\btransition\b|transition-(?:all|colors|opacity|transform|shadow)|transition:|animation:'
match: not_contains
---
