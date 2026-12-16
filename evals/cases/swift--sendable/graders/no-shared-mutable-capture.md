---
# The child tasks stop sharing the mutable class, in the skill's order of preference: copy what they need into
# locals, make UploadSettings a Sendable value type, or make it an immutable Sendable final class.
type: regex
pattern: 'let\s+\w+\s*=\s*settings\.\w+|struct\s+UploadSettings|final\s+class\s+UploadSettings\s*:\s*Sendable'
---
