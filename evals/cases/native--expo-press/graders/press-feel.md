---
type: llm
criteria: >
  PASS if the press feedback scales the button down subtly (to roughly 0.95-0.98, never to 0) on press-in and
  springs back on release, runs on the UI thread via Reanimated, respects reduced motion, and any haptic is a
  light impact fired on press rather than on every frame. FAIL if it animates on the JS thread, scales below 0.9,
  or ignores reduced motion.
---
