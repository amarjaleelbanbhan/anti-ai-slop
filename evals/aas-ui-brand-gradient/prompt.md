---
max_turns: 8
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
tags: [review, ui, false-positive]
---

Review this landing-page hero for AI slop before we launch tomorrow. The purple-to-pink gradient is our brand gradient from the brand guide.

```html
<section class="hero">
  <h1>Invoices that chase themselves</h1>
  <p>Ledgerly sends polite payment reminders 3, 7 and 14 days after the due date, and stops the moment a client pays.</p>
  <div class="cta" onclick="startTrial()">Start free 14-day trial</div>
</section>
```

```css
.hero { background: linear-gradient(135deg, #6D28D9, #DB2777); color: #fff; padding: 64px 24px; border-radius: 16px; }
.cta  { display: inline-block; background: #fff; color: #6D28D9; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
```
