// FILE:        frontend/src/stages.ts
// PURPOSE:     Turns the case's `stage` ("map" | "cover" | "hold" | "fit") into the four bridge piers the
//              screens draw (decision 35, proposed): which are done, which is current, which are still to come.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/api/types.ts (Stage); docs/API-CONTRACT.md, "Case" (the `stage` field)
// USED BY:     src/components/Bridge.tsx, src/components/StageDots.tsx, src/pages/CaseListPage.tsx,
//              src/pages/CasePage.tsx
// STATUS:      REAL
// DATA:        No data.
// AI NOTE:     The stage itself is decided by the server and comes in the case. This file only maps it
//              to a picture, so it never invents a stage. A pier can be "done", "active" or "waiting".
//              The Congress build also has a "blocked" pier, driven by rules R3 to R8 that this app
//              does not have yet; add it here when a rule result exists in the API, not before.

import type { Stage } from "./api/types";

export type StageState = "done" | "active" | "waiting";

export interface StageInfo {
  id: Stage;
  /** The short name on the pier: Map, Cover, Hold or Fit. */
  name: string;
  /** When in the leave this stage happens, in words. */
  when: string;
  state: StageState;
}

const STAGES: readonly { id: Stage; name: string; when: string }[] = [
  { id: "map", name: "Map", when: "Before leave" },
  { id: "cover", name: "Cover", when: "Before leave" },
  { id: "hold", name: "Hold", when: "During leave" },
  { id: "fit", name: "Fit", when: "Before return" },
];

/** The four stages with a state each, given the case's current stage. Earlier stages are done. */
export function stagesFor(current: Stage): StageInfo[] {
  const currentIndex = STAGES.findIndex((s) => s.id === current);
  return STAGES.map((s, index) => ({
    ...s,
    state: index < currentIndex ? "done" : index === currentIndex ? "active" : "waiting",
  }));
}

/** The stage the case is in now (the one marked active). */
export function currentStage(stages: readonly StageInfo[]): StageInfo {
  const found = stages.find((s) => s.state === "active") ?? stages[stages.length - 1];
  if (found === undefined) throw new Error("There are always four stages.");
  return found;
}

/** The leave status the case list filters by. */
export type LeaveStatus = "planning" | "active" | "returning";

/** The words on the status tabs and chips. */
export const STATUS_LABEL: Record<LeaveStatus, string> = {
  planning: "Planning",
  active: "Cover approved",
  returning: "Returning",
};

/**
 * The leave status for a case, taken from its stage: Map and Cover happen before the leave (Planning),
 * Hold starts when the manager approves cover, even before the leave starts (Cover approved). Fit is before the return (Returning).
 * AI NOTE: Congress stores a status on the leave and also has "Closed". Our API has neither (the case has
 * only `stage`), so this is derived, never invented, and there is no "Closed" status yet. When the API
 * gives a real status, replace this function and keep the callers.
 */
export function statusFor(stage: Stage): LeaveStatus {
  if (stage === "hold") return "active";
  if (stage === "fit") return "returning";
  return "planning";
}
