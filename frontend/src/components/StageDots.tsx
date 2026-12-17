// FILE:        frontend/src/components/StageDots.tsx
// PURPOSE:     A small version of the bridge for the case table: four dots on a line, so each row shows
//              at a glance where its leave stands (Map, Cover, Hold or Fit).
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/stages.ts
// USED BY:     src/pages/CaseListPage.tsx
// STATUS:      REAL
// DATA:        No data.
// AI NOTE:     The dots are decorative; the text label on the wrapper says each stage's state, so
//              nothing depends on colour alone.

import type { StageInfo } from "../stages";

/** Draw the four stage dots for one case. */
export function StageDots({ stages }: { stages: readonly StageInfo[] }) {
  const description = stages
    .map((s) => `${s.name}: ${s.state === "done" ? "done" : s.state === "active" ? "now" : "later"}`)
    .join(", ");
  return (
    <span className="stage-dots" role="img" aria-label={description}>
      {stages.map((s, index) => (
        <span key={s.id} className="stage-dots-item">
          {index > 0 && (
            <span
              className={`stage-dots-link${stages[index - 1]?.state === "done" ? " is-done" : ""}`}
              aria-hidden="true"
            />
          )}
          <span className={`stage-dot is-${s.state}`} title={`${s.name}: ${s.when}`} aria-hidden="true" />
        </span>
      ))}
    </span>
  );
}
