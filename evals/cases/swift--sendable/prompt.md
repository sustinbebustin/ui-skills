---
name: swift--sendable
tags: [behavior, swift]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:swift concurrency
invoke_originals: /originals:write-swift
---

{{invoke}}

Swift 6 gives "Passing closure as a 'sending' parameter risks causing data races" and "Capture of 'settings' with non-sendable type 'UploadSettings' in a '@Sendable' closure" here. Make it compile without hiding the warning. Reply with the fixed code in one block and two sentences on why.

```swift
final class UploadSettings {
    var endpoint: URL
    var retryCount: Int
    init(endpoint: URL, retryCount: Int) {
        self.endpoint = endpoint
        self.retryCount = retryCount
    }
}

func uploadAll(_ files: [URL], settings: UploadSettings) async {
    await withTaskGroup(of: Void.self) { group in
        for file in files {
            group.addTask {
                for attempt in 0...settings.retryCount {
                    if (try? await upload(file, to: settings.endpoint)) != nil { break }
                    _ = attempt
                }
            }
        }
    }
}
```
