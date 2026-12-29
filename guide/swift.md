Modern Swift: value types, Swift 6 concurrency, performance and Swift Testing. The commands here are topics, not actions: the word you give names the reference the skill reads before it writes, reviews or fixes Swift. It assumes a Swift 6.3 toolchain and marks unreleased Swift 6.4 features so they aren't used by accident. App screen design is the native skill.

## language

Data modeling, errors and optionals, protocols and generics, API design, macros and modern syntax.

```prompt
/ui:design language review the models in Sources/Orders
/ui:swift language replace the optional flags in ExportModel.swift with an enum
```

Related: concurrency, performance, testing

### How it works

- Models data with `struct` and `enum`, and keeps `class` for identity, shared mutable state, inheritance or resource lifetime.
- Turns sets of flags and optionals that exclude each other into one enum, so invalid combinations can't be written.
- Throws for recoverable failures, with errors that carry context, and uses `precondition` or `fatalError` for programmer mistakes.
- Starts from concrete types and adds a protocol only when code repeats across them. Writes `some P` by default and `any P` when it needs to store mixed types.
- Replaces older forms with current syntax, such as `@Observable` and `if` expressions, when the project's toolchain supports them.

### Check the result

- Each new `class`, protocol or `any` has a reason you can state.
- Contradictory states, such as exporting and failed at once, no longer compile.
- The project builds on its current toolchain, with no Swift 6.4 syntax on 6.3 or earlier.

### Example

Before:

```swift
struct ExportModel {
  var isExporting = false
  var exportedFile: URL?
  var errorMessage: String?
}
```

After:

```swift
struct ExportModel {
  enum State {
    case idle
    case exporting
    case finished(URL)
    case failed(message: String)
  }

  var state = State.idle
}
```

## concurrency

Actor isolation, `Sendable`, structured tasks, concurrency in SwiftUI, and Swift 6 migration.

```prompt
/ui:design concurrency fix the data race in Sources/Media/ImageCache.swift
/ui:swift concurrency migrate the App target to Swift 6
```

Related: performance, language, testing

### How it works

- Keeps code on the main actor until profiling shows a hang, then moves one step at a time: `async`, `@concurrent`, then an `actor`.
- Fixes a data race by not sharing the object first, then by copying a value type, then by isolating it to an actor. Locks and `@unchecked Sendable` come last.
- Prefers `async let` and task groups to loose `Task { }` calls, limits how many children run at once, and checks for cancellation before expensive work.
- Migrates one target at a time, starting with the app layer: turn on complete checking, fix the warnings, then switch the language mode. Refactoring waits until afterwards.
- Assumes the Swift 6.2 model. On 6.1 or earlier, its rules about `async` and `@concurrent` don't apply.

### Check the result

- The target builds with complete concurrency checking and no data-race warnings.
- The fix didn't add `@unchecked Sendable` or `nonisolated(unsafe)` just to silence a warning.
- Work moved off the main thread has a profile that shows the hang it fixes.

### Example

Before:

```swift
final class DownloadCounter: @unchecked Sendable {
  private let lock = NSLock()
  private var counts: [URL: Int] = [:]

  func record(_ url: URL) {
    lock.lock()
    defer { lock.unlock() }
    counts[url, default: 0] += 1
  }

  func count(for url: URL) -> Int {
    counts[url, default: 0]  // reads without the lock
  }
}
```

After:

```swift
actor DownloadCounter {
  private var counts: [URL: Int] = [:]

  func record(_ url: URL) {
    counts[url, default: 0] += 1
  }

  func count(for url: URL) -> Int {
    counts[url, default: 0]
  }
}
```

## performance

Slow paths, memory and reference counting, object lifetime, unsafe code, and C, Objective-C and C++ interop.

```prompt
/ui:design performance Sources/Feed/FeedStore.swift is slow when it removes expired items
/ui:swift performance find the retain cycle in PlayerController.swift
```

Related: concurrency, testing, native:audit

### How it works

- Fixes the algorithm first: calls that are quadratic in a loop, and chained `map` and `filter` stages that allocate an array each in a hot path.
- Relies on measurement for the rest: Instruments' Time Profiler and Allocations, run against a test that covers the slow code.
- Matches the fix to the cost: function calls, memory layout, allocation or copies. Options include `final`, copy-on-write, `InlineArray` and `Span`.
- Breaks a retain cycle by restructuring the objects into a tree where it can, before reaching for `weak`.
- Prefers `Span` to unsafe pointers, and keeps any unsafe code small and inside its closure.

### Check the result

- Profile the same test before and after: the cost that dominated the first trace has dropped.
- Behavior is unchanged and the existing tests still pass.
- For a lifetime fix, nothing depends on exactly when a `deinit` runs.

### Example

Before:

```swift
func removeExpired(from items: inout [FeedItem], now: Date) {
  var index = 0
  while index < items.count {
    if items[index].expiresAt < now {
      items.remove(at: index)  // shifts the rest every time
    } else {
      index += 1
    }
  }
}
```

After:

```swift
func removeExpired(from items: inout [FeedItem], now: Date) {
  items.removeAll { $0.expiresAt < now }
}
```

## testing

Swift Testing for new tests, moving over from XCTest, and logging and debugging.

```prompt
/ui:design testing add tests for Sources/Pricing/PriceParser.swift
/ui:swift testing convert PriceParserTests.swift from XCTest
```

Related: language, concurrency, performance

### How it works

- Writes new tests with `@Test` and `#expect`, and uses `try #require` when a failure should stop the test.
- Turns loops and copied tests into one parameterized test, and groups tests in `struct` suites so state can't leak between them.
- Keeps XCTest for UI automation, performance metrics, and tests that need Objective-C. Both can live in one target, so you can migrate a little at a time.
- Marks a test that fails for reasons outside your control with `withKnownIssue`, so it keeps running, instead of commenting it out.
- For diagnostics, uses `Logger` with a correlation ID instead of `print`, and makes a value public only when it isn't personal.

### Check the result

- Each input shows up as its own case, and a failure names the argument that caused it.
- The tests pass in parallel and in random order, without `.serialized` added to hide a shared dependency.

### Example

Before:

```swift
final class PriceParserTests: XCTestCase {
  func testParsesPrices() {
    let cases = [("$5", 500), ("$0.99", 99), ("$12.50", 1250)]
    for (text, cents) in cases {
      XCTAssertEqual(PriceParser.cents(from: text), cents)
    }
  }
}
```

After:

```swift
struct PriceParserTests {
  @Test(arguments: zip(["$5", "$0.99", "$12.50"], [500, 99, 1250]))
  func parsesPrice(text: String, cents: Int) {
    #expect(PriceParser.cents(from: text) == cents)
  }
}
```
