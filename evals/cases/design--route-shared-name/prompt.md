---
name: design--route-shared-name
tags: [behavior, design, routing]
allowed_tools: [Read, Glob, Grep, Skill]
---

/ui:design animate

In our Expo app the like button should pop when it's tapped. We're on Reanimated 3.

```tsx
export function LikeButton({ liked, onToggle }: Props) {
  return (
    <Pressable onPress={onToggle} hitSlop={8}>
      <Heart filled={liked} size={24} />
    </Pressable>
  );
}
```

Reply with the updated component in a single tsx code block.
