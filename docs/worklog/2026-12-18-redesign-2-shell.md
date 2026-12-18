# Redesign 2: the app frame becomes the Congress crimson rail

- Author: Sadia Noman Tonni
- Branch: feature/redesign-shell
- Date: 2026-12-18

## What I did
Item 2 of `docs/REDESIGN-FROM-CONGRESS.md`. The sidebar is now the crimson rail of the live Congress app: the bold arch mark and "Shetu সেতু", big nav items with icons (Overview, Leaves, People; the first and last for managers and HR only), the bridge-and-sunset picture, the "How Shetu decides" note, and a darker account footer with the name, role and Sign out. On a phone it is a crimson top strip with the nav as tabs. The arch logo is now the Congress mark.

I earlier built a light sidebar from reading the Congress code; the live app shows the crimson one, so this fixes my mistake.

## Congress source
`apps/web/src/components/app-sidebar.tsx`, `illustration.tsx` (the "bridge" drawing), `arch-logo.tsx`, `apps/web/src/app/(workspace)/layout.tsx`, and the `--sidebar*` and `--color-rail*` tokens in `globals.css` (`team-anomaly-ai/shetu-congress`). Rebuilt as `AppShell.tsx`, `BridgeIllustration.tsx`, `ArchLogo.tsx`, `Icon.tsx` (two Lucide shapes added) and plain CSS.

## How it works
Layout only; no data, route or contract change. "Leaves" stays lit on a case page. Hiding the Overview and People links is not security: the server answers 403 (rule 9).

## How I tested it
`npm run typecheck` and `npm run build` pass. `python -m pytest e2e -q`: 6 passed (I installed `e2e/requirements.txt` into my virtual environment first). In Chrome as the manager at 1360 px and 390 px: no sideways scrolling, the name and Sign out stay visible.

## Not finished / known problems
- Left out because our API has nothing behind them: the Congress account switcher, the guided-tour links, the collapsible rail, and the "Mandatory leave" and "Audit log" pages (our audit log is a panel in the case).
- The top bar still says "Leave planning"; Congress shows the organisation name and the AI source. Those need data our API does not send.
- No stubs.
