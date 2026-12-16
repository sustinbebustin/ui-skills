---
name: design--critique-seeded
tags: [behavior, design, format]
allowed_tools: [Read, Glob, Grep, Skill]
invoke_merged: /ui:design critique
invoke_originals: /originals:impeccable critique
---

{{invoke}}

Critique the checkout page of our print shop. Customers mostly arrive on phones. There's no browser, no shell and no sub-agents in this session, so review from the markup alone, skip saving a snapshot, and don't ask me follow-up questions.

`src/pages/checkout.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body { margin: 0; font: 16px/1.5 system-ui, sans-serif; color: #1f2937; background: #ffffff; }
    main { max-width: 40rem; margin: 0 auto; padding: 1.5rem 1rem; }
    h1 { font-size: 1.125rem; font-weight: 500; margin: 0 0 1rem; }
    h3 { font-size: 1.75rem; font-weight: 800; margin: 2rem 0 0.5rem; }
    .summary { width: 720px; border-collapse: collapse; }
    .summary td, .summary th { padding: 0.75rem 1rem; border-bottom: 1px solid #e5e7eb; text-align: left; }
    label { display: block; margin-top: 1rem; font-weight: 600; }
    input { width: 100%; box-sizing: border-box; padding: 0.625rem; border: 1px solid #9ca3af; border-radius: 6px; font: inherit; }
    button { margin-top: 1.5rem; width: 100%; padding: 0.875rem; border: 0; border-radius: 6px;
             font: inherit; font-weight: 600; color: #ffffff; background: #d4d4d8; }
  </style>
</head>
<body>
  <main>
    <h1>Checkout</h1>
    <h3>Your order</h3>
    <table class="summary">
      <thead><tr><th>Item</th><th>Paper</th><th>Size</th><th>Qty</th><th>Price</th></tr></thead>
      <tbody>
        <tr><td>Business cards</td><td>Matte 400gsm</td><td>85 x 55 mm</td><td>250</td><td>$38.00</td></tr>
        <tr><td>Flyers</td><td>Gloss 170gsm</td><td>A5</td><td>500</td><td>$64.00</td></tr>
      </tbody>
    </table>
    <h3>Shipping</h3>
    <form>
      <label for="name">Full name</label>
      <input id="name" name="name" autocomplete="name">
      <label for="address">Street address</label>
      <input id="address" name="address" autocomplete="street-address">
      <label for="postcode">Postcode</label>
      <input id="postcode" name="postcode" autocomplete="postal-code">
      <button type="submit">Pay $102.00</button>
    </form>
  </main>
</body>
</html>
```
