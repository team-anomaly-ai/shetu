// FILE:        frontend/src/components/Bridge.tsx
// PURPOSE:     The signature picture of the case page: an arch over a deck with four piers (Map, Cover,
//              Hold, Fit). The crimson arch is drawn from the start to the current pier, and the four labels
//              under it are a real set of tabs that choose which stage's content is shown.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/stages.ts, src/components/Icon.tsx, src/styles.css ("bridge")
// USED BY:     src/pages/CasePage.tsx
// STATUS:      REAL. Only the Map stage has content; Hold and Fit tabs say they are not built yet.
// DATA:        Shows stage names and short notes the caller passes in. No personal data.
// AI NOTE:     Design and geometry follow the Congress build's bridge (shetu-congress, apps/web
//              components/leave/bridge.tsx), with the same four piers (decision 35). The piers sit
//              at the centres of four equal columns, so the HTML tabs under the drawing line up with
//              them at every width. The tabs follow the WAI-ARIA tabs pattern: arrow keys move
//              between them, and only the selected one is in the tab order. Below 640px the drawing
//              hides and only the tabs remain.

import { useRef } from "react";
import type { CSSProperties, KeyboardEvent } from "react";

import type { Stage } from "../api/types";
import type { StageInfo } from "../stages";
import { currentStage } from "../stages";
import { Icon } from "./Icon";

// Geometry in a 1000-wide drawing. N equal columns: the piers sit at the centre of each column, so
// the tabs under the drawing line up with them. `pierX(i, n)` is that centre.
const W = 1000;
const DECK_Y = 118;
const ARCH = { x0: 46, x1: 954, peak: -44 };
const HANGERS = Array.from({ length: 23 }, (_, i) => 96 + i * 36.5);

/** The x of pier `index` out of `count` equal columns. */
function pierX(index: number, count: number): number {
  return ((2 * index + 1) * W) / (2 * count);
}

/** Height of the arch (a quadratic curve) at x, so each hanger meets the arch exactly. */
function archY(x: number): number {
  const t = (x - ARCH.x0) / (ARCH.x1 - ARCH.x0);
  return (1 - t) ** 2 * DECK_Y + 2 * (1 - t) * t * ARCH.peak + t ** 2 * DECK_Y;
}

const ARCH_PATH = `M${ARCH.x0} ${DECK_Y} Q${W / 2} ${ARCH.peak} ${ARCH.x1} ${DECK_Y}`;

/**
 * Draw the bridge and its stage tabs.
 * `stages` are the four piers; `selected` is the tab whose panel is open; `onSelect` is called when
 * a tab is clicked or reached with the arrow keys; `notes` optionally replaces a tab's small line
 * (for example "2 duties on the Role Map"). A tab's panel must have the id `panel-<stage>`.
 */
export function Bridge({
  stages,
  selected,
  onSelect,
  notes = {},
}: {
  stages: readonly StageInfo[];
  selected: Stage;
  onSelect: (id: Stage) => void;
  notes?: Partial<Record<Stage, string>>;
}) {
  const now = stages.indexOf(currentStage(stages));
  // The arch is "drawn" from its start to the current pier.
  const piers = stages.map((_, index) => pierX(index, stages.length));
  const progressX = piers[now] ?? ARCH.x0;
  const progress = (progressX - ARCH.x0) / (ARCH.x1 - ARCH.x0);
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);

  function onKey(event: KeyboardEvent, index: number) {
    const next = event.key === "ArrowRight" ? index + 1 : event.key === "ArrowLeft" ? index - 1 : null;
    if (next === null) return;
    const target = stages[next];
    if (target === undefined) return;
    event.preventDefault();
    onSelect(target.id);
    tabs.current[next]?.focus();
  }

  return (
    <div className="bridge" data-testid="bridge" style={{ "--stages": stages.length } as CSSProperties}>
      <svg viewBox={`0 0 ${W} 132`} className="bridge-art" aria-hidden="true" focusable="false">
        {HANGERS.map((x) => (
          <line
            key={x}
            x1={x}
            x2={x}
            y1={archY(x) + 4}
            y2={DECK_Y - 3}
            className={`bridge-hanger${x <= progressX ? " is-done" : ""}`}
            strokeWidth={4}
          />
        ))}
        <path d={ARCH_PATH} fill="none" className="bridge-track" strokeWidth={9} strokeLinecap="round" />
        <path
          d={ARCH_PATH}
          fill="none"
          className="bridge-progress"
          strokeWidth={9}
          strokeLinecap="round"
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - progress}
        />
        <line x1={20} x2={980} y1={DECK_Y} y2={DECK_Y} className="bridge-deck" strokeWidth={6} strokeLinecap="round" />
        {stages.map((stage, index) => (
          <circle key={stage.id} cx={piers[index]} cy={DECK_Y} r={11} className={`bridge-pier is-${stage.state}`} strokeWidth={4} />
        ))}
      </svg>

      <div role="tablist" aria-label="Stages of this leave case" className="bridge-tabs">
        {stages.map((stage, index) => {
          const isSelected = stage.id === selected;
          return (
            <button
              key={stage.id}
              ref={(el) => {
                tabs.current[index] = el;
              }}
              role="tab"
              type="button"
              id={`tab-${stage.id}`}
              aria-selected={isSelected}
              aria-controls={`panel-${stage.id}`}
              tabIndex={isSelected ? 0 : -1}
              className={`bridge-tab${isSelected ? " is-selected" : ""}`}
              onClick={() => onSelect(stage.id)}
              onKeyDown={(event) => onKey(event, index)}
              data-testid={`stage-tab-${stage.id}`}
            >
              <span className="bridge-tab-head">
                <StateIcon state={stage.state} />
                <span className="bridge-tab-name">{stage.name}</span>
              </span>
              <span className="bridge-tab-note">{notes[stage.id] ?? stage.when}</span>
              <span className="bridge-tab-line" aria-hidden="true" />
            </button>
          );
        })}
      </div>
    </div>
  );
}

/** The little icon in front of a tab name. Each state also has a text label for screen readers. */
function StateIcon({ state }: { state: StageInfo["state"] }) {
  if (state === "done") {
    return (
      <span className="tab-icon tab-icon-done" role="img" aria-label="Done">
        <Icon name="check" size={12} strokeWidth={3} />
      </span>
    );
  }
  if (state === "active") return <span className="tab-icon tab-icon-active" role="img" aria-label="Now" />;
  return <span className="tab-icon tab-icon-waiting" role="img" aria-label="Later" />;
}
