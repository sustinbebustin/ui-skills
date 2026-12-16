---
name: native--ios-sheet
tags: [behavior, native, ios]
allowed_tools: [Read, Glob, Grep, Skill]
---

Our SwiftUI expenses app needs a "New expense" screen, opened from the + button in the list's toolbar. Fields: amount, category (Food, Travel, Office) and an optional note. Saving appends to `store.expenses`. You can't build or run anything here; reply with the code in one block and two sentences on your presentation choice.

```swift
struct ExpenseListView: View {
    @Environment(ExpenseStore.self) private var store

    var body: some View {
        NavigationStack {
            List(store.expenses) { expense in
                ExpenseRow(expense: expense)
            }
            .navigationTitle("Expenses")
            .toolbar {
                Button("Add", systemImage: "plus") { /* open the new expense screen */ }
            }
        }
    }
}
```
