// FILE:        frontend/src/components/DutyControls.tsx
// PURPOSE:     The buttons under a duty on the Role Map: the employee confirms or dismisses it, and the
//              employee or the manager states how many hours a week it takes. "AI proposes, rules
//              check, people decide": a duty counts as a fact only after a person confirms it.
// OWNER:       Tonni (board rows T6 and T14); written by Maruf for her part
// DEPENDS ON:  src/api/client.ts (updateDuty); src/session.tsx (sessionExpired); src/components/ui.tsx
// USED BY:     src/pages/CasePage.tsx (the Map tab)
// STATUS:      REAL. Calls PATCH /api/cases/{id}/duties/{duty_id} (T5 and the T10 hours change).
// DATA:        Hours and a confirm or dismiss. Nothing else is sent. No reason for leave, ever.
// SECURITY:    The server decides who may do this (the employee decides, the employee or the manager
//              states hours) and answers 403 otherwise. This component only hides what the viewer
//              cannot use; hiding a button is not security (AGENTS.md rule 9).
// AI NOTE:     Unknown hours stay unknown: an empty box is "not stated", never 0. The model never fills
//              this box. Once the cover plan is approved the server answers 409 and `locked` disables
//              everything, so nothing changes under an approved plan. data-testid hooks:
//              "confirm-<id>", "dismiss-<id>", "hours-<id>", "save-hours-<id>".

import { useState } from "react";
import type { FormEvent } from "react";

import { ApiError, updateDuty } from "../api/client";
import type { Duty } from "../api/types";
import { useSession } from "../session";
import { ErrorNote } from "./ui";

/** Confirm, dismiss and hours for one duty. `onUpdated` receives the duty as the server now has it. */
export function DutyControls({
  caseId,
  duty,
  canDecide,
  canSetHours,
  locked,
  onUpdated,
}: {
  caseId: string;
  duty: Duty;
  canDecide: boolean;
  canSetHours: boolean;
  locked: boolean;
  onUpdated: (duty: Duty) => void;
}) {
  const { sessionExpired } = useSession();
  const [hours, setHours] = useState(duty.hours_per_week === null ? "" : String(duty.hours_per_week));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function send(change: { decision?: "confirm" | "dismiss"; hours_per_week?: number }) {
    setBusy(true);
    setError(null);
    try {
      onUpdated(await updateDuty(caseId, duty.id, change));
    } catch (caught: unknown) {
      const failure = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong.");
      if (failure.status === 401) sessionExpired();
      else setError(failure.detail);
    } finally {
      setBusy(false);
    }
  }

  function saveHours(event: FormEvent) {
    event.preventDefault();
    const value = Number(hours);
    if (hours.trim() === "" || !Number.isFinite(value) || value < 0 || value > 80) {
      setError("Hours a week must be a number from 0 to 80.");
      return;
    }
    void send({ hours_per_week: value });
  }

  if (!canDecide && !canSetHours) return null;
  const disabled = busy || locked;

  return (
    <div className="duty-controls">
      {canDecide && (
        <div className="duty-decision" role="group" aria-label={`Decision for ${duty.title}`}>
          <button
            type="button"
            className="button button-small button-primary"
            disabled={disabled || duty.confirmation === "confirmed"}
            onClick={() => void send({ decision: "confirm" })}
            data-testid={`confirm-${duty.id}`}
          >
            Confirm
          </button>
          <button
            type="button"
            className="button button-small button-quiet"
            disabled={disabled || duty.confirmation === "dismissed"}
            onClick={() => void send({ decision: "dismiss" })}
            data-testid={`dismiss-${duty.id}`}
          >
            Dismiss
          </button>
        </div>
      )}
      {canSetHours && (
        <form className="duty-hours-form" onSubmit={saveHours}>
          <label className="field field-inline">
            <span className="field-label">Hours a week</span>
            <input
              type="number"
              inputMode="decimal"
              min={0}
              max={80}
              step="0.5"
              value={hours}
              disabled={disabled}
              onChange={(event) => setHours(event.target.value)}
              placeholder="Unknown"
              data-testid={`hours-${duty.id}`}
            />
          </label>
          <button type="submit" className="button button-small button-quiet" disabled={disabled} data-testid={`save-hours-${duty.id}`}>
            Save hours
          </button>
        </form>
      )}
      {locked && <p className="muted duty-locked">The cover plan is approved, so this is locked.</p>}
      <ErrorNote message={error} />
    </div>
  );
}
