# Redesign 1: the sign-in screen gets the Congress scene

- Author: Sadia Noman Tonni
- Branch: feature/redesign-signin-scene
- Date: 2026-12-18

## What I did
First screen of `docs/REDESIGN-FROM-CONGRESS.md` (item 3). The sign-in's crimson panel now has the Congress picture: a sunrise over a skyline, with the bridge's arch drawing itself over four piers (Before leave, Cover plan, During leave, At return), a crimson gradient behind it, and the Congress slogan "Map the job. Hold the role. Guard the return."

## Congress source
`apps/web/src/components/sign-in-scene.tsx`, the `.scene-*` rules in `apps/web/src/app/globals.css`, and `apps/web/src/app/sign-in/page.tsx` (the panel layout), in `team-anomaly-ai/shetu-congress`. Rebuilt as `frontend/src/components/SignInScene.tsx` and plain CSS; no code copied from the Tailwind build.

## How it works
The scene is decorative SVG and CSS animation (`prefers-reduced-motion` turns the animation off). It reads no data. Our demo-account buttons, form and `data-testid` values (`demo-<userId>`, `sign-in-submit`, `sign-in-error`) are unchanged.

## How I tested it
`npm run typecheck` passes. In Chrome at 1360 px the scene draws and matches the live Congress sign-in; at 390 px there is no sideways scrolling (the panel is hidden below 1024 px as before). I have not run the Selenium suite or `npm run build` in this pull request's final state.

## Not finished / known problems
- Left out on purpose, as the brief says: the Congress "Guided tour" and "Live app" cards and the people search, because our API and routes have nothing behind them.
- The labels name four stages; Hold and Fit are not built yet (their tabs say so). The Congress text under the slogan says nothing moves "for good without the employee's agreement"; I kept our own, truer paragraph.
- No stubs, no contract change.
