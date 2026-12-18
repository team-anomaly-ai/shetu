// FILE:        frontend/src/pages/PeoplePage.tsx
// PURPOSE:     The People page: who is in the workspace, their role, and how many duties they hold in
//              approved cover plans. Managers and HR use it to see who the cover colleagues are.
// OWNER:       Tonni (board row T14)
// DEPENDS ON:  src/api/client.ts (listPeople); src/session.tsx; src/components/ui.tsx;
//              GET /api/people in backend/app/routes/ (Maruf, T11)
// USED BY:     src/App.tsx (route "/people"); the "People" link in src/components/AppShell.tsx
// STATUS:      REAL
// DATA:        Synthetic people only. No reason for leave, no medical or family details.
// SECURITY:    The server allows only the manager and HR to read the list (403 for others); the page
//              reports that answer and also hides the link from everyone else.
// CONTRACT:    docs/API-CONTRACT.md, "Person" and "List people" (proposed, T10).
// AI NOTE:     AGENTS.md rules 6 and 12: `duties_covered` is a plain count. Never turn it into a bar, a
//              score or a ranking, and never sort by it: the list is in alphabetical order.

import { useEffect, useState } from "react";
import { Link } from "react-router";

import { ApiError, listPeople } from "../api/client";
import type { Person } from "../api/types";
import { StatusPanel } from "../components/StatusPanel";
import { Avatar, Empty, PageHeader, Panel } from "../components/ui";
import { ROLE_LABEL } from "../demoAccounts";
import { useSession } from "../session";

type Load = { status: "loading" } | { status: "loaded"; people: Person[] } | { status: "failed"; error: ApiError };

/** Load the people list and show it, or the matching error panel (403 for a person who may not read it). */
export function PeoplePage() {
  const { sessionExpired } = useSession();
  const [load, setLoad] = useState<Load>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoad({ status: "loading" });
    listPeople()
      .then((people) => {
        if (!cancelled) setLoad({ status: "loaded", people });
      })
      .catch((caught: unknown) => {
        if (cancelled) return;
        const error = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong while loading the people.");
        if (error.status === 401) sessionExpired();
        else setLoad({ status: "failed", error });
      });
    return () => {
      cancelled = true;
    };
  }, [attempt, sessionExpired]);

  if (load.status === "loading") return <StatusPanel tone="loading" title="Loading the people…" testId="people-loading" />;
  if (load.status === "failed") {
    if (load.error.code === "forbidden") {
      return (
        <StatusPanel tone="denied" title="You cannot open the people list" testId="people-forbidden" actions={<Link to="/" className="button button-quiet">Go to my cases</Link>}>
          <p>{load.error.detail}</p>
          <p className="muted">Only a manager or HR can read it. The server checked this, not the screen.</p>
        </StatusPanel>
      );
    }
    return (
      <StatusPanel
        tone="error"
        title="The people could not be loaded"
        testId="people-error"
        actions={
          <button type="button" className="button button-primary" onClick={() => setAttempt((n) => n + 1)}>
            Try again
          </button>
        }
      >
        <p>{load.error.detail}</p>
      </StatusPanel>
    );
  }

  // Alphabetical, on purpose: never ordered by how many duties someone holds (rule 6).
  const people = [...load.people].sort((a, b) => a.name.localeCompare(b.name));
  return (
    <div className="stack" data-testid="people">
      <PageHeader title="People" description="Everyone in this workspace. Cover colleagues hold duties only after a manager approves a plan." />
      <Panel>
        {people.length === 0 ? (
          <Empty title="No people to show" testId="people-empty" />
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th scope="col">Name</th>
                  <th scope="col">Role</th>
                  <th scope="col">Duties held in approved plans</th>
                </tr>
              </thead>
              <tbody>
                {people.map((person) => (
                  <tr key={person.id} className="table-row" data-testid={`person-${person.id}`}>
                    <td data-label="Name">
                      <span className="row-link">
                        <Avatar name={person.name} />
                        <span className="row-name">{person.name}</span>
                      </span>
                    </td>
                    <td data-label="Role">{ROLE_LABEL[person.role]}</td>
                    <td data-label="Duties held">{person.duties_covered}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </div>
  );
}
