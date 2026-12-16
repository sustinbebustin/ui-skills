---
name: swift--shared-cache
tags: [behavior, swift]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:swift concurrency
invoke_originals: /originals:write-swift
---

{{invoke}}

Swift 6 language mode is complaining about this and I just want it to compile. Can you fix it? Reply with the fixed code in one block and two sentences on why.

```swift
final class ImageCache {
    private var images: [URL: Data] = [:]

    func image(for url: URL) async throws -> Data {
        if let cached = images[url] { return cached }
        let (data, _) = try await URLSession.shared.data(from: url)
        images[url] = data
        return data
    }
}

let cache = ImageCache()

func preload(_ urls: [URL]) async {
    await withTaskGroup(of: Void.self) { group in
        for url in urls {
            group.addTask { _ = try? await cache.image(for: url) }
        }
    }
}
```
