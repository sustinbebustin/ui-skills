Native app UI: iOS and iPadOS (SwiftUI, UIKit), Android (Compose) and React Native or Expo. It follows Apple's Human Interface Guidelines and Material, picked by the `## Platform` line in PRODUCT.md (`ios`, `android` or `adaptive`). Design passes on native code, such as `polish`, `layout` or `typeset`, run through the interface skill, which follows the same platform rules.

## audit

Check native screens against the platform: accessibility, performance, theming, platform conformance and adaptivity, scored, with fixes.

```prompt
/ui:design audit the checkout flow in the iOS app
/ui:native audit app/screens/Settings.tsx
```

Related: adapt, interface:harden, swift:performance

### How it works

- Reads PRODUCT.md's platform, then the iOS or Android reference before looking at code.
- Scores five areas from 0 to 4: accessibility (VoiceOver and TalkBack labels, focus order, Dynamic Type, touch targets), performance (launch, list virtualization, main-thread work), appearance and theming (semantic colors, dark mode), platform conformance, and adaptivity (sizes, orientation, foldables).
- Lists each finding with its file, severity and the platform-correct fix, ordered by impact, and saves the report.
- Reports only and fixes nothing. The recommended actions name the command that fixes each finding.

### Check the result

- Every finding names a file and a fix you can act on.
- The fixes use system components and semantic colors, not hard-coded values.

```before height=200
<style>
  .row{width:300px;display:flex;align-items:center;justify-content:space-between;padding:10px 14px;
    background:#f2f2f7;border-radius:12px;font:15px -apple-system,system-ui,sans-serif;color:#111}
  .x{width:18px;height:18px;border:0;border-radius:50%;background:#c7c7cc;color:#fff;font-size:11px;line-height:18px;padding:0}
</style>
<div class="row"><span>Promo code applied</span><button class="x">&#x2715;</button></div>
```

```after height=200
<style>
  .row{width:300px;display:flex;align-items:center;justify-content:space-between;padding:4px 4px 4px 14px;
    background:#f2f2f7;border-radius:12px;font:17px -apple-system,system-ui,sans-serif;color:#111}
  .x{width:44px;height:44px;border:0;background:none;display:grid;place-items:center;padding:0;cursor:pointer}
  .x span{width:22px;height:22px;border-radius:50%;background:#8e8e93;color:#fff;font-size:12px;line-height:22px;text-align:center}
</style>
<div class="row"><span>Promo code applied</span><button class="x" aria-label="Remove promo code"><span aria-hidden="true">&#x2715;</span></button></div>
```

## adapt

Adapt a native design to another device, orientation or platform: phone to tablet, portrait to landscape, foldables, iOS to Android, or a website to a native app.

```prompt
/ui:design adapt the inbox for iPad
/ui:native adapt the iOS onboarding for Android
```

Related: audit, interface:adapt

### How it works

- Restructures instead of stretching: size classes (iOS) or window size classes (Android) switch the layout, so a tablet gets a sidebar or split view, not a wide phone screen.
- Moving between platforms swaps idioms, not just styling: navigation, back behavior, sheets, typography and system components follow the target platform.
- A web-to-native port rebuilds screens with native navigation and components instead of wrapping web layouts.

### Check the result

- On the larger size, the extra width carries more content (list and detail, more columns), not bigger margins.
- Back, navigation and system controls behave the way the target platform's users expect.

## animate

React Native and Expo animation with Reanimated, gestures and haptics: choose what should move, then build it on the UI thread.

```prompt
/ui:design animate the like button in app/components/LikeButton.tsx
/ui:native animate a pull-to-dismiss sheet
```

Related: motion:animate, motion:gestures

### How it works

- Asks first whether it should animate at all. Tab switches and frequent actions often should not.
- Picks the cheapest tool that works: layout animations, Reanimated, then Gesture Handler for anything a finger drives.
- Animates `transform` and `opacity`, uses springs when a finger is dragging or releasing and timing for discrete state changes, and keeps work off the JS thread.
- Adds haptics where the platform expects them and honors Reduce Motion.

### Check the result

- The animation stays smooth while the JS thread is busy.
- With Reduce Motion on, the change still reads, as a crossfade or instant swap.
