// FILE:        frontend/src/components/BridgeIllustration.tsx
// PURPOSE:     The small bridge-and-sunset picture at the foot of the sidebar.
// OWNER:       Tonni (board row T14)
// DEPENDS ON:  nothing (plain React)
// USED BY:     src/components/AppShell.tsx
// STATUS:      REAL. Decorative only: it reads no data.
// DATA:        None.
// AI NOTE:     Ported from the Congress build, apps/web/src/components/illustration.tsx (the "bridge"
//              drawing; team-anomaly-ai/shetu-congress, "original artwork from the approved Shetu
//              prototype"), as plain SVG (decisions 34 and 35). Hidden from screen readers.

/** The picture. `className` sets its width; it keeps its proportions. */
export function BridgeIllustration({ className }: { className?: string }) {
  return (
    <svg
      aria-hidden="true"
      focusable="false"
      viewBox="0 0 250 174"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeWidth={1.9}
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <circle cx="175" cy="50" r="33" fill="#ee6f5c" stroke="none" />
      <path
        d="M0 100L35 100V85h10V59h7V49h3V58h8V67h9v10h5V61h13V48h7V34h3v14h8v37h7V72h16v14h12V67h15v28h26V66h14V52h5V70h13V49h6V43h10v48h18v40H0"
        fill="#cc2745"
        stroke="none"
      />
      <path d="M-28 118Q127 -35 275 118" stroke="#fcabb0" strokeWidth="3" />
      {Array.from({ length: 18 }, (_, i) => (
        <path key={i} stroke="#f7a2ac" strokeWidth="1.15" d={`M${i * 15} ${42 + 0.00337 * (i * 15 - 124) ** 2}V119`} />
      ))}
      <path d="M0 119H250M37 120v17m55-17v17m59-17v17m56-17v17" stroke="#ffd1bd" strokeWidth="4" />
      <path
        d="M0 137h250M46 144h61m46 1h32m-58 7h37m-95 6h24m-72-7h13M127 20q4-3 8 3 3-6 8-6m-76 9q4 0 7 5 3-6 9-7M189 36q3 0 7 3 3-5 8-5"
        stroke="#f9b5b0"
        strokeWidth="1.4"
      />
    </svg>
  );
}
