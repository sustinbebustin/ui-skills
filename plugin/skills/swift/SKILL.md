---
name: swift
description: "Modern Swift: value types, Swift 6 concurrency and data-race safety, protocols and generics, API design, performance and ARC, Swift Testing, macros and Swift 6 migration. Use when writing, reviewing or migrating Swift, or fixing a data race, hang, retain cycle or slow path. Not for app screen design (native skill)."
argument-hint: "[language|concurrency|performance|testing] [target]"
---

# Swift

How to write Swift the way the language wants to be written, current through Swift 6.4.

**Toolchain baseline: Swift 6.3.** Check `swift --version`. Everything here compiles on 6.3 unless marked ⚠, which flags unreleased Swift 6.4 features. Concurrency guidance assumes the Swift 6.2 model — if the project is on 6.1 or earlier, the concurrency reference's rules about `async` and `@concurrent` do not apply.

The through-line: **Swift is a progressive-disclosure language. Start with the simplest, most static, most single-threaded thing that works, and buy dynamism — concurrency, reference semantics, existentials, unsafe pointers — only where you can point at the reason.** Every rule below is an application of that.

Model this hierarchy of defaults. Move down a level only with a reason you can state:

| Need         | Reach for               | Move down only when                                        |
| ------------ | ----------------------- | ---------------------------------------------------------- |
| Data         | `struct` / `enum`       | you need identity, sharing, or inheritance                 |
| Abstraction  | concrete type           | you have repeated code across types                        |
| Polymorphism | `some P` (generic)      | you need heterogeneous storage → `any P`                   |
| Execution    | main actor, synchronous | profiling shows a hang → `async` → `@concurrent` → `actor` |
| Memory       | `Array`, `String`       | profiling shows the cost → `InlineArray`, `Span`           |
| Safety       | safe API                | C interop or a measured hot path → `Unsafe*`               |

Before writing or fixing code, Read the reference for the work at hand (the topic argument names it, as `reference/<topic>.md`), even for a one-line fix: [language](reference/language.md) (value types, errors and optionals, protocols and generics, API design, macros, modern syntax), [concurrency](reference/concurrency.md) (isolation, Sendable, structured concurrency, SwiftUI, Swift 6 migration), [performance](reference/performance.md) (measuring, ARC, unsafe code and interop), [testing](reference/testing.md) (Swift Testing, logging and debugging).

## Quick Reference

| Need | Reach for | Not |
| --- | --- | --- |
| A data type | `struct` / `enum` | `class` without identity or sharing |
| Shared mutable state | `actor`, or `@MainActor` class | `class` + a lock you must remember |
| Move work off the main thread | `@concurrent func … async` | `Task.detached`, `DispatchQueue.global()` |
| A library API's isolation | `nonisolated` | `@MainActor`, `@concurrent` |
| Fixed number of parallel jobs | `async let` | N unstructured `Task`s |
| Dynamic number of parallel jobs | `withTaskGroup` (bounded) | one task per element, unbounded |
| Children that return nothing | `withDiscardingTaskGroup` | `withTaskGroup` you never drain |
| Work tied to a UI event | `Task { }` inside the callback | making the callback `async` |
| Fixing a data race | stop sharing the object | `@unchecked Sendable` |
| A shared model class | non-`Sendable`, or `@MainActor` | `Sendable` + manual locking |
| Blocking primitive across `await` | nothing — restructure | `DispatchSemaphore`, `NSCondition` |
| Polymorphism | `some P` | `any P` unless you need storage |
| Heterogeneous collection | `[any P]` | a class hierarchy |
| Shared behavior, no customization | constrained `extension` | a new protocol |
| A customization point | protocol **requirement** | a method only in an extension |
| Breaking a reference cycle | restructure to a tree | `weak` + `withExtendedLifetime` |
| Removing matching elements | `removeAll(where:)` — O(n) | `remove(at:)` in a loop — O(n²) |
| Direct access to contiguous memory | `.span` | `withUnsafeBufferPointer` |
| Fixed-size buffer in a hot path | `InlineArray<N, T>` | `Array` |
| A new test | `@Test` + `#expect` | `XCTestCase` + `XCTAssertEqual` |
| The same test over many inputs | `@Test(arguments:)` | a `for` loop, or copy-paste |
| Halting a test on failure | `try #require` | `continueAfterFailure = false` |
| A temporarily broken test | `withKnownIssue` | `.disabled`, or commenting it out |
| Diagnostics in shipping code | `Logger` + a correlation ID | `print` |
| Deciding to optimize | Instruments on a profiled test | intuition |

