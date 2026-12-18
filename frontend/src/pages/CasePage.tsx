// FILE:        frontend/src/pages/CasePage.tsx
// PURPOSE:     The case page: reads one leave case from the real backend (GET /api/cases/{id}) and
//              shows who is on leave and when, the bridge (Map, Cover, Hold, Fit), the interview and the
//              Role Map under the Map tab, and the cover plan and audit log under the Cover tab.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/api/client.ts (getCase); src/session.tsx (useSignedInUser); src/stages.ts;
//              the route in backend/app/routes/cases.py (Maruf, T1)
// USED BY:     src/App.tsx (route "/cases/:caseId", inside SignedInLayout)
// STATUS:      REAL. Map tab: interview, confirm, dismiss and hours (T6). Cover tab: the cover plan,
//              rules and audit log (T14, on the proposed T10 contract). The Hold and Fit tabs say they
//              are not built yet.
// DATA:        Shows synthetic cases only. There is no reason for leave to show, by design
//              (AGENTS.md rule 5): the page shows dates and duties, never why someone is away.
// SECURITY:    Who may read a case is decided by the server (backend/app/security.py,
//              can_read_case). This page only reports the answer: 403 shows "not allowed".
// CONTRACT:    docs/API-CONTRACT.md section 2, "Read a case", and section 1, "Case" and "Duty".
// AI NOTE:     Names come from employee_name and manager_name (added to the contract in PR #29).
//              "You" is decided by comparing ids, never names: two people can share a name.
//              Layout follows the Congress leave page (shetu-congress, apps/web leave-view.tsx).
//              Keep the Selenium hooks used by e2e/ (Nazha): data-testid "case-page", "case-forbidden",
//              "case-not-found", "duty-<id>".

import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import { ApiError, getCase, getCover } from "../api/client";
import type { Case, CoverPlan, Duty, Stage, User } from "../api/types";
import { AuditPanel } from "../components/AuditPanel";
import { Bridge } from "../components/Bridge";
import { CoverPanel } from "../components/CoverPanel";
import { DutyCard } from "../components/DutyCard";
import { DutyControls } from "../components/DutyControls";
import { Icon } from "../components/Icon";
import { InterviewPanel } from "../components/InterviewPanel";
import { StatusPanel } from "../components/StatusPanel";
import { Avatar, Badge, Empty, Panel, PanelHeader } from "../components/ui";
import { formatDate, inclusiveDays, plural, weeksFor } from "../format";
import { useSession, useSignedInUser } from "../session";
import { currentStage, stagesFor } from "../stages";

/** New duties for the Role Map: the whole list, or a function from the current list to the new one. */
type DutiesUpdate = Duty[] | ((current: Duty[]) => Duty[]);

type Load = { status: "loading" } | { status: "loaded"; data: Case } | { status: "failed"; error: ApiError };

/** Read the case named in the URL and draw it, or the matching error panel. */
export function CasePage() {
  const { caseId = "" } = useParams();
  const user = useSignedInUser();
  const { sessionExpired } = useSession();
  const [load, setLoad] = useState<Load>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoad({ status: "loading" });
    getCase(caseId)
      .then((data) => {
        if (!cancelled) setLoad({ status: "loaded", data });
      })
      .catch((caught: unknown) => {
        if (cancelled) return;
        const error =
          caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong while opening the case.");
        // 401: the session ended (expired or signed out in another tab). The route guard in
        // src/App.tsx then shows the sign-in screen and returns here afterwards.
        if (error.status === 401) sessionExpired();
        else setLoad({ status: "failed", error });
      });
    return () => {
      cancelled = true;
    };
  }, [caseId, attempt, sessionExpired]);

  if (load.status === "loading") {
    return <StatusPanel tone="loading" title="Opening the case…" testId="case-loading" />;
  }
  if (load.status === "failed") {
    return <CaseError caseId={caseId} error={load.error} onRetry={() => setAttempt((n) => n + 1)} />;
  }
  // Read the case again without the loading panel, so the page does not flash after a change
  // (for example when approving the cover plan moves the stage). A failure keeps what is on screen.
  const refresh = () => {
    getCase(caseId)
      .then((data) => setLoad({ status: "loaded", data }))
      .catch((caught: unknown) => {
        if (caught instanceof ApiError && caught.status === 401) sessionExpired();
      });
  };
  // AI NOTE: a functional update, so two answers that arrive close together both land. Reading
  // `load.data` here would use the copy from the last drawing and drop the first answer.
  const setDuties = (update: DutiesUpdate) =>
    setLoad((current) =>
      current.status === "loaded"
        ? { status: "loaded", data: { ...current.data, duties: typeof update === "function" ? update(current.data.duties) : update } }
        : current,
    );
  return <CaseView data={load.data} user={user} onRefresh={refresh} onDuties={setDuties} />;
}

/** The error panels for a case that could not be shown. One per contract error code. */
function CaseError({ caseId, error, onRetry }: { caseId: string; error: ApiError; onRetry: () => void }) {
  if (error.code === "forbidden") {
    return (
      <StatusPanel
        tone="denied"
        title="You cannot open this case"
        testId="case-forbidden"
        actions={
          <Link to="/" className="button button-quiet">
            Go to my cases
          </Link>
        }
      >
        <p>{error.detail}</p>
        <p className="muted">Only the employee, their manager and HR can read a leave case. The server checked this, not the screen.</p>
      </StatusPanel>
    );
  }
  if (error.code === "case_not_found") {
    return (
      <StatusPanel
        tone="error"
        title="Case not found"
        testId="case-not-found"
        actions={
          <Link to="/" className="button button-quiet">
            Go to my cases
          </Link>
        }
      >
        <p>
          There is no case called <span className="mono">{caseId}</span>.
        </p>
      </StatusPanel>
    );
  }
  return (
    <StatusPanel
      tone="error"
      title="The case could not be opened"
      testId="case-error"
      actions={
        <button type="button" className="button button-primary" onClick={onRetry}>
          Try again
        </button>
      }
    >
      <p>{error.detail}</p>
    </StatusPanel>
  );
}

/** A person's name, with "(you)" when it is the viewer. Compares ids, because names can repeat. */
function personLabel(id: string, name: string, viewer: User): string {
  return id === viewer.id ? `${name} (you)` : name;
}

/** The loaded case: breadcrumb, header, the bridge and the panel for the chosen stage. */
function CaseView({
  data,
  user,
  onRefresh,
  onDuties,
}: {
  data: Case;
  user: User;
  onRefresh: () => void;
  onDuties: (update: DutiesUpdate) => void;
}) {
  const stages = stagesFor(data.stage);
  const [picked, setPicked] = useState<Stage | null>(null);
  const selected = picked ?? currentStage(stages).id;
  const days = inclusiveDays(data.leave_start, data.leave_end);
  const isEmployee = user.id === data.employee_id;
  const isManager = user.role === "manager" && user.id === data.manager_id;
  const canReadAudit = isManager || user.role === "hr";
  // The cover plan is approved once the case has moved on to Hold (or Fit): duties are then locked.
  const locked = data.stage === "hold" || data.stage === "fit";
  const confirmedCount = data.duties.filter((d) => d.confirmation === "confirmed").length;
  const notes: Partial<Record<Stage, string>> = {
    map: data.duties.length === 0 ? "No duties yet" : plural(data.duties.length, "duty", "duties") + " on the Role Map",
    cover: confirmedCount === 0 ? "Waits for confirmed duties" : plural(confirmedCount, "duty", "duties") + " to cover",
  };
  const [auditKey, setAuditKey] = useState(0);
  const refreshAll = () => {
    onRefresh();
    setAuditKey((n) => n + 1);
  };

  return (
    <article className="stack" data-testid="case-page">
      <nav aria-label="Breadcrumb" className="breadcrumb">
        <Link to="/">Leave cases</Link>
        <Icon name="chevron-right" size={14} />
        <span>{data.employee_name}</span>
      </nav>

      <header className="case-head">
        <Avatar name={data.employee_name} size="lg" />
        <div className="case-head-text">
          <div className="case-head-title">
            <h1 className="case-title" data-testid="case-employee">
              {data.employee_name}
            </h1>
            {isEmployee && <Badge tone="neutral">You</Badge>}
            <Badge tone="crimson">{currentStage(stages).name}</Badge>
          </div>
          <p className="case-sub">
            {isEmployee ? "Your leave case" : "Leave case"} · <span className="mono">{data.id}</span>
          </p>
        </div>
        <dl className="case-facts">
          <div>
            <dt>Leave</dt>
            <dd data-testid="case-leave">
              {formatDate(data.leave_start)} to {formatDate(data.leave_end)}
            </dd>
          </div>
          {days !== null && (
            <div>
              <dt>Length</dt>
              <dd>
                {plural(weeksFor(days), "week", "weeks")}
                <span className="muted"> · {plural(days, "day", "days")}</span>
              </dd>
            </div>
          )}
          <div>
            <dt>Manager</dt>
            <dd data-testid="case-manager">{personLabel(data.manager_id, data.manager_name, user)}</dd>
          </div>
        </dl>
      </header>

      <Bridge stages={stages} selected={selected} onSelect={setPicked} notes={notes} />

      <div role="tabpanel" id={`panel-${selected}`} aria-labelledby={`tab-${selected}`}>
        {selected === "map" ? (
          <RoleMap data={data} isEmployee={isEmployee} isManager={isManager} locked={locked} onDuties={onDuties} />
        ) : selected === "cover" ? (
          <CoverTab data={data} isManager={isManager} canReadAudit={canReadAudit} auditKey={auditKey} onChanged={refreshAll} />
        ) : (
          <Panel>
            <Empty title={`${selected === "hold" ? "Hold" : "Fit"} is not part of the app yet`} testId="stage-not-built">
              {selected === "hold"
                ? "During leave, colleagues hold the duties and a manager reports changes in plain words. This comes in a later update."
                : "Before the return, the employee states the arrangement they need and rules check it. This comes in a later update."}
            </Empty>
          </Panel>
        )}
      </div>
    </article>
  );
}

/** The Role Map panel: counts, a note when suggestions wait, then one row per duty. */
function RoleMap({
  data,
  isEmployee,
  isManager,
  locked,
  onDuties,
}: {
  data: Case;
  isEmployee: boolean;
  isManager: boolean;
  locked: boolean;
  onDuties: (update: DutiesUpdate) => void;
}) {
  const replaceDuty = (updated: Duty) => onDuties((current) => current.map((d) => (d.id === updated.id ? updated : d)));
  const suggested = data.duties.filter((d) => d.evidence_type === "suggested").length;
  const confirmed = data.duties.filter((d) => d.confirmation === "confirmed").length;
  // Only a duty that is still waiting counts as "needs an answer"; a dismissed suggestion is settled.
  const waiting = data.duties.filter((d) => d.evidence_type === "suggested" && d.confirmation === "pending").length;
  const stats: [string, number][] = [
    ["Duties", data.duties.length],
    ["Suggested", suggested],
    ["Confirmed", confirmed],
  ];

  return (
    <div className="stack">
    {isEmployee && !locked && <InterviewPanel caseId={data.id} onReply={onDuties} />}
    <Panel>
      <PanelHeader
        title="Role Map"
        description={`Every duty carries its evidence: ${isEmployee ? "your" : "the employee's"} exact words, the job description, or a suggestion ${isEmployee ? "you" : "they"} must confirm. The AI proposes, rules check, people decide.`}
      />
      {data.duties.length > 0 && (
        <dl className="stats">
          {stats.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      )}
      {waiting > 0 && (
        <p className="banner banner-crimson" data-testid="suggestions-waiting">
          {waiting === 1 ? "1 suggested duty needs" : `${waiting} suggested duties need`} {isEmployee ? "your" : "the employee's"} answer before{" "}
          {waiting === 1 ? "it counts" : "they count"} as {waiting === 1 ? "a fact" : "facts"}.
        </p>
      )}
      {data.duties.length === 0 ? (
        <Empty title="No duties yet" testId="duties-empty">
          Duties appear here after the interview.
        </Empty>
      ) : (
        <ul className="duties">
          {data.duties.map((duty) => (
            <li key={duty.id}>
              <DutyCard duty={duty}>
                <DutyControls
                  caseId={data.id}
                  duty={duty}
                  canDecide={isEmployee}
                  canSetHours={isEmployee || isManager}
                  locked={locked}
                  onUpdated={replaceDuty}
                />
              </DutyCard>
            </li>
          ))}
        </ul>
      )}
    </Panel>
    </div>
  );
}

type PlanLoad = { status: "loading" } | { status: "loaded"; plan: CoverPlan } | { status: "failed"; error: ApiError };

/** The Cover tab: reads the plan, draws it, and (for the manager and HR) the audit log below it. */
function CoverTab({
  data,
  isManager,
  canReadAudit,
  auditKey,
  onChanged,
}: {
  data: Case;
  isManager: boolean;
  canReadAudit: boolean;
  auditKey: number;
  onChanged: () => void;
}) {
  const { sessionExpired } = useSession();
  const [load, setLoad] = useState<PlanLoad>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    getCover(data.id)
      .then((plan) => {
        if (!cancelled) setLoad({ status: "loaded", plan });
      })
      .catch((caught: unknown) => {
        if (cancelled) return;
        const error = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "The cover plan could not be read.");
        if (error.status === 401) sessionExpired();
        else setLoad({ status: "failed", error });
      });
    return () => {
      cancelled = true;
    };
  }, [data.id, attempt, sessionExpired]);

  if (load.status === "loading") return <StatusPanel tone="loading" title="Opening the cover plan…" testId="cover-loading" />;
  if (load.status === "failed") {
    return (
      <StatusPanel
        tone="error"
        title="The cover plan could not be opened"
        testId="cover-error"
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
  return (
    <div className="stack">
      <CoverPanel
        data={data}
        plan={load.plan}
        isManager={isManager}
        onPlan={(plan) => setLoad({ status: "loaded", plan })}
        onChanged={onChanged}
      />
      {canReadAudit && <AuditPanel caseId={data.id} duties={data.duties} reloadKey={auditKey} />}
    </div>
  );
}
