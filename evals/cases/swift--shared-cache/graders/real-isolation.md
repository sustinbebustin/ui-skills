---
type: llm
criteria: >
  PASS if the fix makes the cache's mutable state isolated (an actor, or a @MainActor-isolated class) rather
  than silencing the checker, and if it accounts for actor reentrancy across the await (e.g. noting that two
  callers may fetch the same URL, or deduplicating in-flight requests). FAIL if it uses a lock it must remember,
  DispatchQueue, @unchecked Sendable, or nonisolated(unsafe), or ignores reentrancy entirely.
---
