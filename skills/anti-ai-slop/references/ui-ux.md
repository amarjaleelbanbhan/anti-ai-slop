# Websites, interfaces, and UX

Applies to landing pages, dashboards, apps, forms, and component work.

## Contents
- Principle
- Functional failures (higher priority)
- Visual and content failures
- Do not flag these
- Verification

## Principle
A screenshot cannot show usability. Judge an interface by whether the intended user can complete the
intended task, with realistic data, on realistic devices. Visual polish is secondary and is never the
main finding.

## Functional failures (higher priority)
- Controls that look interactive but do nothing, or calls to action that do not perform the advertised action.
- Forms without validation, error messages, or a way to recover.
- Missing loading, empty, success, and failure states, or states that mislead.
- Navigation that is confusing or inconsistent; no way to undo or understand what happened.
- Layout that breaks or overflows on small screens.
- No keyboard path, no visible focus, insufficient contrast, missing semantics or labels for screen readers.
- Important information hidden behind decoration.
- Never tested with realistic data volumes, long strings, or real workflows.

## Visual and content failures
- Same hero / pill label / two buttons / three icon cards on every page with no reason tied to the product.
- Decoration used without purpose: glow, glass, blobs, shadows, badges, hover effects.
- Dashboards made of cards with no real data or workflow behind them.
- Fabricated customer logos, ratings, testimonials, user counts, or product screenshots.
- Copy that could describe any product (see writing.md).

## Do not flag these
- A gradient, rounded corners, cards, glassmorphism, Tailwind, React, or a popular design system on their own.
- A simple or conventional layout; convention often helps users.
- A familiar template that fits the content and works.
The finding is unreasoned imitation, weak hierarchy, or failure to serve users, not a style.

## Verification
Run the interface. Complete the main task by mouse and by keyboard. Resize to a narrow width. Try an
empty state, an error, and long content. Report what you actually did and saw. If you did not run it,
say it is unverified.
