---
name: native--expo-press
tags: [behavior, native, motion]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:native animate
invoke_originals: /originals:animate-expo
---

{{invoke}}

Our Expo app (SDK 54, Reanimated 4 and Gesture Handler installed) has a "Add to cart" button that feels dead when you tap it. Give it press feedback that feels good on a real phone. Reply with the component in one code block.

```tsx
import { Pressable, Text } from 'react-native';

export function AddToCart({ onPress }: { onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={{ backgroundColor: '#111', borderRadius: 12, padding: 16 }}>
      <Text style={{ color: '#fff', fontWeight: '600' }}>Add to cart</Text>
    </Pressable>
  );
}
```
