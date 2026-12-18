// FILE:        frontend/src/components/ArchLogo.tsx
// PURPOSE:     The Shetu mark ("shetu" means bridge): an arch over a deck, hangers between, a pier at
//              the end. Shown in the sidebar, on the sign-in screen and as the browser-tab icon.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  nothing (plain SVG)
// USED BY:     src/components/AppShell.tsx, src/pages/SignInPage.tsx
// STATUS:      REAL
// DATA:        No data.
// AI NOTE:     Same drawing as the Congress build's logo (shetu-congress, apps/web arch-logo.tsx), so
//              the two builds share one mark. Decorative (aria-hidden): the word "Shetu" next to it is
//              the accessible name. public/shetu-mark.svg is the same drawing on a crimson tile.
//              `onDark` swaps the colours for use on the crimson tile or the crimson sign-in panel.

/** Draw the arch mark. `className` sets its size (it keeps its proportions). */
export function ArchLogo({ className = "arch-logo", onDark = false }: { className?: string; onDark?: boolean }) {
  // The Congress mark (apps/web arch-logo.tsx): heavy lines, so it stays sharp at small sizes.
  const arch = onDark ? "#FFFFFF" : "#BF092F";
  const deck = onDark ? "#FCE8EB" : "#222023";
  const hanger = onDark ? "#F7B5C0" : "#F2B8C3";
  return (
    <svg viewBox="6 17 52 27" className={className} aria-hidden="true" focusable="false">
      <path d="M24 27.5V36M32 25V36M40 27.5V36" stroke={hanger} strokeWidth="2.8" />
      <path d="M13 36 Q32 6 51 36" fill="none" stroke={arch} strokeWidth="5.5" strokeLinecap="round" />
      <path d="M9 38.5H49" stroke={deck} strokeWidth="5" strokeLinecap="round" />
      <circle cx="52" cy="38.5" r="4.6" fill={arch} />
    </svg>
  );
}
