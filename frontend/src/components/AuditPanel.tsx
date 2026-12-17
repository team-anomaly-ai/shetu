// FILE:        frontend/src/components/AuditPanel.tsx
// PURPOSE:     The audit log of one case: every proposal and every decision, with who and when, oldest
//              first from the server and shown newest first. A person has the last word, and the
//              record shows who it was.
// OWNER:       Tonni (board row T14); written by Maruf for her part
// DEPENDS ON:  src/api/client.ts (getAudit); src/api/types.ts (AuditEvent); src/components/ui.tsx
// USED BY:     src/pages/CasePage.tsx (the Cover tab, for the manager of the case and for HR)
// STATUS:      REAL. Reads GET /api/cases/{id}/audit (T10 contract, proposed).
// DATA:        Names, actions and times. The log never holds interview text or any reason for leave.
// SECURITY:    The server answers 403 to everyone but the manager of the case and HR. This panel is only
//              drawn for those roles, but the server is the check.
// AI NOTE:     `reloadKey` makes the panel read the log again after the cover plan changes. The action
//              words are written here in plain English; an unknown action is shown as it is, never hidden.

import { useEffect, useState } from "react";

import { ApiError, getAudit } from "../api/client";
import type { AuditEvent, Duty } from "../api/types";
import { Panel, PanelHeader, Empty, ErrorNote } from "./ui";

const ACTIONS: Record<string, string> = {
  duty_confirmed: "confirmed a duty",
  duty_dismissed: "dismissed a duty",
  duty_hours_set: "stated the hours of a duty",
  cover_proposed: "asked for a cover plan",
  availability_recorded: "recorded spare hours",
  assignment_changed: "changed who holds a duty",
  cover_approved: "approved the cover plan",
};

const TIME = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "UTC" });

/** "2026-12-17T09:00:00" becomes "17 Dec, 09:00" (UTC). Text that is not a date is shown as it is. */
function when(iso: string): string {
  const time = new Date(iso.endsWith("Z") || /[+-]\d\d:\d\d$/.test(iso) ? iso : `${iso}Z`);
  return Number.isNaN(time.getTime()) ? iso : `${TIME.format(time)} UTC`;
}

/** The audit list. `duties` lets an event say which duty it was about. */
export function AuditPanel({ caseId, duties, reloadKey }: { caseId: string; duties: Duty[]; reloadKey: number }) {
  const [events, setEvents] = useState<AuditEvent[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    getAudit(caseId)
      .then((rows) => {
        if (!cancelled) {
          setEvents(rows);
          setError(null);
        }
      })
      .catch((caught: unknown) => {
        if (!cancelled) setError(caught instanceof ApiError ? caught.detail : "The audit log could not be read.");
      });
    return () => {
      cancelled = true;
    };
  }, [caseId, reloadKey]);

  const title = (dutyId: string | null) => duties.find((d) => d.id === dutyId)?.title ?? null;

  return (
    <Panel testId="audit-panel">
      <PanelHeader title="Audit log" description="Every proposal and every decision, with who made it and when. Nobody's reason for leave is ever recorded." />
      {error !== null && <ErrorNote message={error} />}
      {events !== null && events.length === 0 && <Empty title="Nothing recorded yet">Decisions appear here as people make them.</Empty>}
      {events !== null && events.length > 0 && (
        <ol className="audit-list">
          {[...events].reverse().map((event) => {
            const about = title(event.duty_id);
            return (
              <li key={event.id} className="audit-item" data-testid="audit-item">
                <p className="audit-line">
                  <strong>{event.actor_name}</strong> {ACTIONS[event.action] ?? event.action}
                  {about !== null && <span className="muted">: {about}</span>}
                </p>
                <p className="audit-time muted">{when(event.at)}</p>
              </li>
            );
          })}
        </ol>
      )}
    </Panel>
  );
}
