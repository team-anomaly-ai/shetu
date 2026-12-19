// FILE:        frontend/src/pages/CaseListPage.tsx
// PURPOSE:     The first page after sign-in: the leave cases the signed-in person may read, from
//              GET /api/cases. Status tabs with counts (All, Planning, Cover approved, Returning) filter the
//              list, a List/Cards switch changes how it looks, and every row or card opens the case page.
//              Each shows who is on leave, the status, the dates, the current stage with a small bridge,
//              and who manages it.
// OWNER:       Tonni (board row T14)
// DEPENDS ON:  src/api/client.ts (listCases); src/session.tsx; src/stages.ts; src/components/StageDots.tsx;
//              the route in backend/app/routes/cases.py (Maruf, T1)
// USED BY:     src/App.tsx (route "/", inside SignedInLayout)
// STATUS:      REAL
// DATA:        Shows synthetic names and dates only. No reason for leave exists to show.
// SECURITY:    The server decides which cases are in the list (can_read_case). The page shows
//              exactly what it gets; it never adds or hides cases itself. The tabs only filter what
//              the server already sent.
// CONTRACT:    docs/API-CONTRACT.md section 2, "List my cases" (CaseSummary rows, no duties).
// AI NOTE:     Redesign item 4 (docs/REDESIGN-FROM-CONGRESS.md), ported from the Congress files
//              shetu-congress apps/web/src/app/(workspace)/leaves/page.tsx and components/leaves-table.tsx,
//              leave-status.tsx. This lists leave cases, one per absence, not people's work. Do not add
//              sorting by workload, scores or anything that ranks people (AGENTS.md rules 6 and 12).
//              An empty list is normal (a cover colleague today), not an error. NOT BUILT because our API
//              has no data or route for it: the "Closed" status, job titles under names, and the "New
//              leave" button (asked of Maruf on docs/TEAM-BOARD.md). The status is derived from the
//              case's stage (see statusFor in src/stages.ts). Keep the Selenium hooks (data-testid
//              "case-card-<id>" on the link that opens a case, in both views, "cases-empty",
//              "case-list") used by e2e/ (Nazha). Below 640px a list row becomes a stacked card.

import { useEffect, useState } from "react";
import { Link } from "react-router";

import { ApiError, listCases } from "../api/client";
import type { CaseSummary, User } from "../api/types";
import { Icon, type IconName } from "../components/Icon";
import { StageDots } from "../components/StageDots";
import { StatusPanel } from "../components/StatusPanel";
import { Avatar, Empty, PageHeader } from "../components/ui";
import { formatDate, inclusiveDays, plural, weeksFor } from "../format";
import { useSession, useSignedInUser } from "../session";
import { STATUS_LABEL, currentStage, stagesFor, statusFor, type LeaveStatus } from "../stages";

type Filter = "all" | LeaveStatus;
type View = "list" | "cards";

const FILTERS: readonly Filter[] = ["all", "planning", "active", "returning"];
const VIEWS: readonly { id: View; label: string; icon: IconName }[] = [
  { id: "list", label: "List", icon: "list" },
  { id: "cards", label: "Cards", icon: "layout-grid" },
];

type Load = { status: "loading" } | { status: "loaded"; cases: CaseSummary[] } | { status: "failed"; error: ApiError };

/** Load the signed-in person's cases and show them, an empty message, or an error panel. */
export function CaseListPage() {
  const user = useSignedInUser();
  const { sessionExpired } = useSession();
  const [load, setLoad] = useState<Load>({ status: "loading" });
  const [filter, setFilter] = useState<Filter>("all");
  const [view, setView] = useState<View>("list");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoad({ status: "loading" });
    listCases()
      .then((cases) => {
        if (!cancelled) setLoad({ status: "loaded", cases });
      })
      .catch((caught: unknown) => {
        if (cancelled) return;
        const error = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong while loading your cases.");
        // 401: the session ended; the guard in src/App.tsx shows the sign-in screen.
        if (error.status === 401) sessionExpired();
        else setLoad({ status: "failed", error });
      });
    return () => {
      cancelled = true;
    };
  }, [attempt, sessionExpired]);

  if (load.status === "loading") {
    return <StatusPanel tone="loading" title="Loading your cases…" testId="cases-loading" />;
  }
  if (load.status === "failed") {
    return (
      <StatusPanel
        tone="error"
        title="Your cases could not be loaded"
        testId="cases-error"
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

  const { cases } = load;
  const shown = filter === "all" ? cases : cases.filter((c) => statusFor(c.stage) === filter);
  return (
    <div className="stack" data-testid="case-list">
      <PageHeader title={user.role === "employee" ? "Your leave case" : "Leave cases"} description={listIntro(user, cases.length)} />

      {cases.length === 0 ? (
        <div className="panel">
          <Empty title="Nothing to show yet" testId="cases-empty">
            There are no leave cases for you to see. A cover colleague will see the duties they hold here once cover plans exist.
          </Empty>
        </div>
      ) : (
        <>
          <div className="leaves-controls">
            <div role="tablist" aria-label="Filter by status" className="leaves-tabs">
              {FILTERS.map((f) => {
                const count = f === "all" ? cases.length : cases.filter((c) => statusFor(c.stage) === f).length;
                return (
                  <button
                    key={f}
                    type="button"
                    role="tab"
                    aria-selected={filter === f}
                    className={`leaves-tab${filter === f ? " is-active" : ""}`}
                    onClick={() => setFilter(f)}
                    data-testid={`filter-${f}`}
                  >
                    {f === "all" ? "All" : STATUS_LABEL[f]}
                    <span className="leaves-tab-count">{count}</span>
                  </button>
                );
              })}
            </div>
            <div role="group" aria-label="Leave view" className="leaves-views">
              {VIEWS.map((v) => (
                <button
                  key={v.id}
                  type="button"
                  aria-pressed={view === v.id}
                  className={`leaves-view${view === v.id ? " is-active" : ""}`}
                  onClick={() => setView(v.id)}
                  data-testid={`view-${v.id}`}
                >
                  <Icon name={v.icon} />
                  {v.label}
                </button>
              ))}
            </div>
          </div>

          {shown.length === 0 ? (
            <div className="panel">
              <Empty title="No leaves here" testId="cases-filter-empty">
                Try another filter.
              </Empty>
            </div>
          ) : view === "list" ? (
            <CaseTable cases={shown} user={user} />
          ) : (
            <CaseCards cases={shown} user={user} />
          )}
        </>
      )}
    </div>
  );
}

/** One sentence under the title, so each role knows why they see these cases. */
function listIntro(user: User, count: number): string {
  if (count === 0) return "Nothing to show yet.";
  switch (user.role) {
    case "employee":
      return "Open your case to see your Role Map.";
    case "manager":
      return `${plural(count, "case", "cases")} where you are the manager. Filter by leave status.`;
    case "hr":
      return `${plural(count, "case", "cases")}. HR can read every case. Filter by leave status.`;
    case "colleague":
      return `${plural(count, "case", "cases")}.`;
  }
}

const STATUS_ICON: Record<LeaveStatus, IconName> = {
  planning: "calendar-clock",
  active: "calendar-range",
  returning: "corner-up-left",
};

/** A small tinted chip with the leave status. The words carry the meaning; the colour only reinforces it. */
function StatusChip({ status }: { status: LeaveStatus }) {
  return (
    <span className={`leave-status is-${status}`}>
      <Icon name={STATUS_ICON[status]} size={14} />
      {STATUS_LABEL[status]}
    </span>
  );
}

/** What every row and card needs, worked out once from a case. */
function describe(summary: CaseSummary, user: User) {
  const days = inclusiveDays(summary.leave_start, summary.leave_end);
  const stages = stagesFor(summary.stage);
  return {
    stages,
    now: currentStage(stages),
    status: statusFor(summary.stage),
    dates: `${formatDate(summary.leave_start)} to ${formatDate(summary.leave_end)}`,
    // The week and day counts are computed by code, never by the AI (AGENTS.md rule 3).
    length: days === null ? null : `${plural(weeksFor(days), "week", "weeks")} · ${plural(days, "day", "days")}`,
    name: summary.employee_id === user.id ? `${summary.employee_name} (you)` : summary.employee_name,
    manager: summary.manager_id === user.id ? "You" : summary.manager_name,
    href: `/cases/${encodeURIComponent(summary.id)}`,
  };
}

/** The list view: a table with a shaded header. Every row is one link, so it is one tab stop. */
function CaseTable({ cases, user }: { cases: CaseSummary[]; user: User }) {
  return (
    <div className="leaves-list">
      <table className="table leaves-table" aria-label="Leave cases">
        <thead>
          <tr>
            <th scope="col">Employee</th>
            <th scope="col">Status</th>
            <th scope="col">Leave dates</th>
            <th scope="col">Current stage</th>
            <th scope="col">Manager</th>
          </tr>
        </thead>
        <tbody>
          {cases.map((summary) => (
            <CaseRow key={summary.id} summary={summary} user={user} />
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** One case row: who is on leave, the status, when, where it stands, and who manages it. */
function CaseRow({ summary, user }: { summary: CaseSummary; user: User }) {
  const d = describe(summary, user);
  return (
    <tr className="table-row">
      <td data-label="Employee">
        <Link to={d.href} className="row-link" data-testid={`case-card-${summary.id}`}>
          <Avatar name={summary.employee_name} />
          <span className="row-person">
            <span className="row-name">{d.name}</span>
            <span className="row-sub">
              Case <span className="mono">{summary.id}</span>
            </span>
          </span>
        </Link>
      </td>
      <td data-label="Status">
        <StatusChip status={d.status} />
      </td>
      <td data-label="Leave dates">
        <span className="row-strong">{d.dates}</span>
        {d.length !== null && <span className="row-sub">{d.length}</span>}
      </td>
      <td data-label="Current stage">
        <span className="row-stage">
          <span className="row-stage-text">
            <span className="row-strong">{d.now.name}</span>
            <span className="row-sub">{d.now.when}</span>
          </span>
          <StageDots stages={d.stages} />
        </span>
      </td>
      <td data-label="Manager" className="row-manager">
        <span className="row-manager-name">{d.manager}</span>
        <Icon name="chevron-right" className="row-chevron" />
      </td>
    </tr>
  );
}

/** The cards view: one tinted card per case, the tint following the leave status. */
function CaseCards({ cases, user }: { cases: CaseSummary[]; user: User }) {
  return (
    <ul className="leaves-cards">
      {cases.map((summary) => {
        const d = describe(summary, user);
        return (
          <li key={summary.id} className={`leave-card is-${d.status}`}>
            <div className="leave-card-top">
              <div className="leave-card-who">
                <Avatar name={summary.employee_name} size="lg" />
                <div>
                  <h3 className="leave-card-name">{d.name}</h3>
                  <span className="row-sub">
                    Case <span className="mono">{summary.id}</span>
                  </span>
                </div>
              </div>
              <StatusChip status={d.status} />
            </div>
            <div className="leave-card-dates">
              <Icon name="calendar-days" />
              <span className="row-strong-inline">{d.dates}</span>
              {d.length !== null && <span className="leave-card-length">{d.length}</span>}
            </div>
            <div className="leave-card-stage">
              <div>
                <b>{d.now.name}</b>
                <p className="leave-card-note">{d.now.when}</p>
              </div>
              <StageDots stages={d.stages} />
            </div>
            <div className="leave-card-foot">
              <span>Manager: {d.manager}</span>
              <Link to={d.href} className="leave-card-open" data-testid={`case-card-${summary.id}`}>
                Open leave
                <Icon name="chevron-right" />
              </Link>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
