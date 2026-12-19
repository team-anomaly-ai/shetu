// FILE:        frontend/src/components/StageDots.tsx
// PURPOSE:     The small bridge for the case list: an arch over a deck with four piers (Map, Cover, Hold,
//              Fit). The crimson part of the arch shows how far the leave has come, so each row shows
//              where its case stands at a glance.
// OWNER:       Tonni (board row T14)
// DEPENDS ON:  src/stages.ts (StageInfo, currentStage)
// USED BY:     src/pages/CaseListPage.tsx
// STATUS:      REAL
// DATA:        No data.
// AI NOTE:     Ported from the Congress MiniBridge (shetu-congress, apps/web/src/components/stage-dots.tsx
//              and MiniBridge in components/leave/bridge.tsx), redesign item 4. The drawing is
//              decorative; the aria-label on the wrapper says each stage's state, so nothing depends on
//              colour alone. The Congress "blocked" pier is not here: no rule result exists in our API.

import type { StageInfo } from "../stages";

const DECK = 30;
const CROWN = 5;
const PIER_START = 20;
const PIER_GAP = 44;
// The control point that makes a quadratic curve from deck level up to CROWN and back down.
const CONTROL = 2 * CROWN - DECK;

/** A point on the arch at t (0 = left foot, 1 = right foot). */
function archPoint(x0: number, x1: number, t: number) {
  return {
    x: x0 + (x1 - x0) * t,
    y: (1 - t) ** 2 * DECK + 2 * (1 - t) * t * CONTROL + t ** 2 * DECK,
  };
}

/** The part of the arch from its left foot up to t, as an SVG path. */
function archUpTo(x0: number, x1: number, t: number): string {
  const end = archPoint(x0, x1, t);
  const cx = x0 + ((x1 - x0) / 2) * t;
  return `M${x0} ${DECK} Q${cx} ${DECK + (CONTROL - DECK) * t} ${end.x} ${end.y}`;
}

/** Draw the mini bridge for one case. `stages` always has four entries, one of them active. */
export function StageDots({ stages }: { stages: readonly StageInfo[] }) {
  const description = stages
    .map((s) => `${s.name}: ${s.state === "done" ? "done" : s.state === "active" ? "now" : "later"}`)
    .join(", ");
  const piers = stages.map((_, i) => PIER_START + i * PIER_GAP);
  const x0 = piers[0] ?? PIER_START;
  const x1 = piers[piers.length - 1] ?? PIER_START;
  const activeIndex = Math.max(0, stages.findIndex((s) => s.state === "active"));
  const progress = stages.length > 1 ? activeIndex / (stages.length - 1) : 0;
  const hangers = 3 * (stages.length - 1);

  return (
    <span className="stage-dots" role="img" aria-label={description}>
      <svg viewBox="0 0 172 40" aria-hidden="true" focusable="false">
        {Array.from({ length: hangers - 1 }, (_, k) => {
          const t = (k + 1) / hangers;
          const { x, y } = archPoint(x0, x1, t);
          return <line key={k} x1={x} x2={x} y1={y} y2={DECK} className={t <= progress + 0.001 ? "sd-hanger is-done" : "sd-hanger"} />;
        })}
        <path d={archUpTo(x0, x1, 1)} className="sd-arch" />
        {progress > 0 && <path d={archUpTo(x0, x1, progress)} className="sd-arch-done" />}
        <line x1={4} x2={168} y1={DECK} y2={DECK} className="sd-deck" />
        {stages.map((s, i) => (
          <circle key={s.id} cx={piers[i]} cy={DECK} r={5} className={`sd-pier is-${s.state}`} />
        ))}
      </svg>
    </span>
  );
}
