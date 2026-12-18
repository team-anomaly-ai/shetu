// FILE:        frontend/src/pages/OverviewPage.tsx
// PURPOSE:     The manager's and HR's overview: a few numbers about the leave cases they may read, and a
//              "needs attention" list that says, per case, what a person has to decide next.
// OWNER:       Tonni (board row T14)
// DEPENDS ON:  src/api/client.ts (listCases, getCase, getCover); src/session.tsx; src/stages.ts;
//              src/components/ui.tsx; the routes in backend/app/routes/ (Maruf, T1, T5, T11)
// USED BY:     src/App.tsx (route "/overview"); the "Overview" link in src/components/AppShell.tsx
// STATUS:      PARTIAL: no leave calendar yet (an optional extra in docs/UPDATE-2-PLAN.md).
// DATA:        Synthetic cases only. Counts of cases, duties and open questions; never a reason for
//              leave and never anything about a person's performance.
// SECURITY:    The server decides which cases come back and who may read a cover plan. This page only
//              draws what it gets. A person who is not a manager or HR is told the page is not for them.
// AI NOTE:     AGENTS.md rules 6 and 12: no scores, no ranking, no workload view of a person. The list
//              is sorted by leave start date (the case that starts first comes first), never by
//              anyone's output. All numbers here are counted by code from the API replies (rule 3).
//              The one request per case (case and cover plan) is fine for a handful of cases; if cases
//              grow into the hundreds, ask Maruf (T1) for a summary route.

import { useEffect, useState } from "react";
import { Link } from "react-router";

import { ApiError, getCase, getCover, listCases } from "../api/client";
import type { Case, CoverPlan } from "../api/types";
import { StatusPanel } from "../components/StatusPanel";
import { Avatar, Badge, Empty, PageHeader, Panel, PanelHeader } from "../components/ui";
import type { Tone } from "../components/ui";
import { plural } from "../format";
import { useSession, useSignedInUser } from "../session";

/** One case with its cover plan, or `null` for the plan when it could not be read. */
interface CaseWithPlan {
  data: Case;
  plan: CoverPlan | null;
}

type Load = { status: "loading" } | { status: "loaded"; items: CaseWithPlan[] } | { status: "failed"; error: ApiError };

/** One line in the needs-attention list. */
interface Attention {
  caseId: string;
  employeeName: string;
  tone: Tone;
  label: string;
  text: string;
}

/**
 * Work out what a person must do next for one case. Pure: the same case and plan always give the
 * same lines, so it can be tested and explained. Returns an empty list when nothing is waiting.
 */
export function attentionFor({ data, plan }: CaseWithPlan): Attention[] {
  const lines: Attention[] = [];
  const add = (tone: Tone, label: string, text: string) =>
    lines.push({ caseId: data.id, employeeName: data.employee_name, tone, label, text });

  const waiting = data.duties.filter((d) => d.evidence_type === "suggested" && d.confirmation === "pending").length;
  if (waiting > 0) {
    add("crimson", "Employee to answer", `${plural(waiting, "suggested duty", "suggested duties")} not yet confirmed or dismissed.`);
  }

  const confirmed = data.duties.filter((d) => d.confirmation === "confirmed");
  const noHours = confirmed.filter((d) => d.hours_per_week === null).length;
  if (noHours > 0) {
    add("gold", "Hours missing", `${plural(noHours, "confirmed duty has", "confirmed duties have")} no hours per week yet.`);
  }

  if (plan?.approved) return lines;
  if (plan !== null && plan.assignments.length > 0) {
    const firstFailing = plan.findings.find((f) => !f.ok);
    if (firstFailing) {
      add("crimson", "Rule fails", firstFailing.message);
    } else {
      add("gold", "Waiting for approval", "The cover plan passes the rules and waits for the manager to approve it.");
    }
  } else if (confirmed.length > 0) {
    add("gold", "No cover plan", `${plural(confirmed.length, "confirmed duty", "confirmed duties")} still without a cover plan.`);
  }
  return lines;
}

/** Load every case the person may read, with its cover plan where one can be read. */
async function loadAll(): Promise<CaseWithPlan[]> {
  const summaries = await listCases();
  const cases = await Promise.all(summaries.map((s) => getCase(s.id)));
  return Promise.all(
    cases.map(async (data) => {
      // A plan that cannot be read (for example 403) simply leaves the cover lines out.
      const plan = await getCover(data.id).catch(() => null);
      return { data, plan };
    }),
  );
}

/** The overview page: numbers, then what needs attention. */
export function OverviewPage() {
  const user = useSignedInUser();
  const { sessionExpired } = useSession();
  const [load, setLoad] = useState<Load>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);
  const allowed = user.role === "manager" || user.role === "hr";

  useEffect(() => {
    if (!allowed) return;
    let cancelled = false;
    setLoad({ status: "loading" });
    loadAll()
      .then((items) => {
        if (!cancelled) setLoad({ status: "loaded", items });
      })
      .catch((caught: unknown) => {
        if (cancelled) return;
        const error = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong while loading the overview.");
        if (error.status === 401) sessionExpired();
        else setLoad({ status: "failed", error });
      });
    return () => {
      cancelled = true;
    };
  }, [allowed, attempt, sessionExpired]);

  if (!allowed) {
    return (
      <StatusPanel tone="denied" title="The overview is for managers and HR" testId="overview-not-allowed" actions={<Link to="/" className="button button-quiet">Go to my cases</Link>}>
        <p>Your own case is on the leave cases page.</p>
      </StatusPanel>
    );
  }
  if (load.status === "loading") return <StatusPanel tone="loading" title="Loading the overview…" testId="overview-loading" />;
  if (load.status === "failed") {
    return (
      <StatusPanel
        tone="error"
        title="The overview could not be loaded"
        testId="overview-error"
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

  const { items } = load;
  const duties = items.flatMap((i) => i.data.duties);
  const stats: [string, number][] = [
    ["Leave cases", items.length],
    ["Confirmed duties", duties.filter((d) => d.confirmation === "confirmed").length],
    ["Questions waiting", duties.filter((d) => d.evidence_type === "suggested" && d.confirmation === "pending").length],
    ["Plans approved", items.filter((i) => i.plan?.approved).length],
  ];
  // Earliest leave start first. ISO dates sort correctly as text. Never ordered by anyone's output.
  const ordered = [...items].sort((a, b) => a.data.leave_start.localeCompare(b.data.leave_start));
  const attention = ordered.flatMap(attentionFor);

  return (
    <div className="stack" data-testid="overview">
      <PageHeader title="Overview" description="What is going on across the leave cases you can read, and what a person has to decide next." />
      <Panel>
        <dl className="stats stats-four" data-testid="overview-stats">
          {stats.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </Panel>
      <Panel>
        <PanelHeader title="Needs attention" description="One line per open decision. Open the case to act on it." />
        {attention.length === 0 ? (
          <Empty title="Nothing is waiting" testId="overview-empty">
            {duties.length === 0 ? "No duties have been mapped yet. They appear after the employee's interview." : "Every duty has an answer and every plan is settled."}
          </Empty>
        ) : (
          <ul className="attention" data-testid="attention-list">
            {attention.map((line, index) => (
              <li key={`${line.caseId}-${index}`}>
                <Link to={`/cases/${encodeURIComponent(line.caseId)}`} className="attention-row">
                  <Avatar name={line.employeeName} size="sm" />
                  <span className="attention-text">
                    <span className="row-name">{line.employeeName}</span>
                    <span className="row-sub">{line.text}</span>
                  </span>
                  <Badge tone={line.tone}>{line.label}</Badge>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
