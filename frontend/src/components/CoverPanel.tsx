// FILE:        frontend/src/components/CoverPanel.tsx
// PURPOSE:     The Cover tab: the AI proposes who holds each confirmed duty, the rules R3 (coverage),
//              R4 (weekly capacity) and R9 (only the manager approves) check it and say which duty and
//              which day fail, and only the manager approves. "AI proposes, rules check, people decide."
// OWNER:       Tonni (board row T14); written by Maruf for her part
// DEPENDS ON:  src/api/client.ts (getCover, proposeCover, recordAvailability, changeAssignment,
//              approveCover); src/api/types.ts; src/format.ts; src/components/ui.tsx, Icon.tsx
// USED BY:     src/pages/CasePage.tsx (the Cover tab)
// STATUS:      REAL screen on the PROPOSED T10 contract. Until Mahadi's `propose_cover` (T12) and
//              Nazha's rules (T13) are merged, the backend answers with stand-ins, and `mode` says
//              "replay": the panel labels that plainly and never shows it as a live AI.
// DATA:        Duty titles, colleague names, dates and spare hours. No reason for leave, ever.
// SECURITY:    The server checks who may propose, change and approve (only the manager of the case) and
//              recomputes the rules on approval, so a stale screen cannot approve a plan that fails.
//              This panel only hides the buttons a viewer cannot use.
// AI NOTE:     Never show a pass the server did not give: `can_approve` comes from the server and the
//              Approve button follows it. A failing finding is shown in words with its rule, and the
//              colour is only a second signal (crimson = blocked, leaf = passes, gold = waits).
//              Unknown spare hours stay unknown: a blank box means "not recorded", not 0.
//              data-testid hooks: "cover-panel", "cover-propose", "cover-approve", "cover-approved",
//              "finding-<rule>", "assignment-<duty id>", "spare-<person id>", "save-spare-<person id>".

import { useState } from "react";
import type { FormEvent } from "react";

import { ApiError, approveCover, changeAssignment, proposeCover, recordAvailability } from "../api/client";
import type { Case, CoverPlan, Finding } from "../api/types";
import { formatDate } from "../format";
import { useSession } from "../session";
import { Icon } from "./Icon";
import { Badge, Empty, ErrorNote, Panel, PanelHeader } from "./ui";

const RULE_NAME: Record<Finding["rule"], string> = {
  R3: "Every duty has an owner on every day",
  R4: "Nobody carries more than their spare hours",
  R9: "Only the manager approves",
};

/** One rule result: pass or blocked, the rule, and the sentence the rule gave. */
function FindingRow({ finding }: { finding: Finding }) {
  return (
    <li className={`finding finding-${finding.ok ? "ok" : "fail"}`} data-testid={`finding-${finding.rule}`} data-ok={finding.ok}>
      <Icon name={finding.ok ? "check" : "alert-circle"} size={16} />
      <div className="finding-text">
        <p className="finding-message">{finding.message}</p>
        <p className="finding-rule muted">
          Rule {finding.rule}: {RULE_NAME[finding.rule]} · {finding.ok ? "passes" : "blocked"}
        </p>
      </div>
    </li>
  );
}

/** The cover plan for one case. `onChanged` asks the page to read the case again (the stage may move). */
export function CoverPanel({
  data,
  plan,
  isManager,
  onPlan,
  onChanged,
}: {
  data: Case;
  plan: CoverPlan;
  isManager: boolean;
  onPlan: (plan: CoverPlan) => void;
  onChanged: () => void;
}) {
  const { sessionExpired } = useSession();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [blocked, setBlocked] = useState<Finding[]>([]);

  const confirmed = data.duties.filter((d) => d.confirmation === "confirmed");
  const dutyTitle = (id: string) => data.duties.find((d) => d.id === id)?.title ?? id;
  const colleagues = plan.availability.map((a) => ({ id: a.person_id, name: a.person_name }));

  async function run(action: () => Promise<CoverPlan>, refreshCase: boolean) {
    setBusy(true);
    setError(null);
    setBlocked([]);
    try {
      onPlan(await action());
      if (refreshCase) onChanged();
    } catch (caught: unknown) {
      const failure = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong.");
      if (failure.status === 401) sessionExpired();
      else {
        setError(failure.detail);
        setBlocked(failure.findings);
      }
    } finally {
      setBusy(false);
    }
  }

  const propose = () => run(() => proposeCover(data.id), true);
  const approve = () => run(() => approveCover(data.id), true);

  return (
    <div className="stack" data-testid="cover-panel">
      <Panel>
        <PanelHeader
          title="Cover plan"
          description="The AI proposes who holds each confirmed duty. Rules check the plan against the calendar and against what each colleague can spare. Only the manager approves."
          actions={
            plan.mode !== null && (
              <Badge tone={plan.mode === "live" ? "leaf" : "gold"} testId="cover-mode">
                {plan.mode === "live" ? "Live AI" : "Recorded suggestion (replay)"}
              </Badge>
            )
          }
        />

        {plan.approved && (
          <p className="banner banner-leaf" data-testid="cover-approved">
            The manager approved this plan. It is locked: duties, hours and spare hours no longer change under it.
          </p>
        )}

        {plan.assignments.length === 0 ? (
          <Empty title="No cover plan yet" testId="cover-empty">
            {confirmed.length === 0
              ? "A plan can start once at least one duty on the Role Map is confirmed by the employee."
              : `${confirmed.length} confirmed ${confirmed.length === 1 ? "duty is" : "duties are"} waiting for an owner.`}
            {isManager && (
              <p>
                <button
                  type="button"
                  className="button button-primary"
                  disabled={busy || confirmed.length === 0}
                  onClick={() => void propose()}
                  data-testid="cover-propose"
                >
                  {busy ? "Proposing…" : "Propose cover"}
                </button>
              </p>
            )}
          </Empty>
        ) : (
          <div className="table-wrap">
            <table className="table cover-table">
              <thead>
                <tr>
                  <th>Duty</th>
                  <th>Held by</th>
                  <th>Dates</th>
                  <th>Why this colleague</th>
                </tr>
              </thead>
              <tbody>
                {plan.assignments.map((a) => (
                  <tr key={a.id} data-testid={`assignment-${a.duty_id}`}>
                    <td className="row-strong">{dutyTitle(a.duty_id)}</td>
                    <td>
                      {isManager && !plan.approved ? (
                        <select
                          aria-label={`Who holds ${dutyTitle(a.duty_id)}`}
                          value={a.cover_person_id}
                          disabled={busy}
                          onChange={(event) => void run(() => changeAssignment(data.id, a.id, event.target.value), false)}
                          data-testid={`assignee-${a.duty_id}`}
                        >
                          {colleagues.map((c) => (
                            <option key={c.id} value={c.id}>
                              {c.name}
                            </option>
                          ))}
                        </select>
                      ) : (
                        a.cover_person_name
                      )}
                    </td>
                    <td>
                      {formatDate(a.start_date)} to {formatDate(a.end_date)}
                    </td>
                    <td className="muted">{a.rationale}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {isManager && plan.assignments.length > 0 && !plan.approved && (
          <div className="cover-actions">
            <button type="button" className="button button-quiet" disabled={busy} onClick={() => void propose()} data-testid="cover-propose">
              Propose again
            </button>
          </div>
        )}
      </Panel>

      {plan.assignments.length > 0 && (
        <Panel>
          <PanelHeader title="What the rules say" description="Every rule is shown, passing or blocked. A blocked rule names the duty and the day, so it can be fixed." />
          <ul className="findings">
            {plan.findings.map((finding, index) => (
              <FindingRow key={`${finding.rule}-${finding.duty_id ?? finding.person_id ?? index}`} finding={finding} />
            ))}
          </ul>
          {isManager && !plan.approved && (
            <div className="cover-actions">
              <button
                type="button"
                className="button button-primary"
                disabled={busy || !plan.can_approve}
                onClick={() => void approve()}
                data-testid="cover-approve"
              >
                Approve cover plan
              </button>
              {!plan.can_approve && <span className="muted">Approval stays off until every rule passes.</span>}
            </div>
          )}
          {!isManager && !plan.approved && <p className="muted cover-note">Only the manager of this leave can approve the plan.</p>}
          <ErrorNote message={error} />
          {blocked.length > 0 && (
            <ul className="findings">
              {blocked.map((finding, index) => (
                <FindingRow key={index} finding={finding} />
              ))}
            </ul>
          )}
        </Panel>
      )}

      {isManager && <SparePanel plan={plan} busy={busy} onSave={(personId, hours) => run(() => recordAvailability(data.id, personId, hours), false)} />}
    </div>
  );
}

/** Spare hours a week for each colleague: the manager types what each can spare. */
function SparePanel({
  plan,
  busy,
  onSave,
}: {
  plan: CoverPlan;
  busy: boolean;
  onSave: (personId: string, hours: number) => Promise<void>;
}) {
  const locked = plan.approved;
  return (
    <Panel>
      <PanelHeader
        title="Spare hours"
        description="How many hours a week each colleague can spare. If nothing is recorded, the rule says so; it never guesses."
      />
      {plan.availability.length === 0 ? (
        <Empty title="No spare hours recorded">Spare hours appear here once they are recorded for this leave.</Empty>
      ) : (
        <ul className="spare-list">
          {plan.availability.map((a) => (
            <li key={a.person_id}>
              <SpareRow personId={a.person_id} name={a.person_name} hours={a.spare_hours_per_week} disabled={busy || locked} onSave={onSave} />
            </li>
          ))}
        </ul>
      )}
    </Panel>
  );
}

function SpareRow({
  personId,
  name,
  hours,
  disabled,
  onSave,
}: {
  personId: string;
  name: string;
  hours: number;
  disabled: boolean;
  onSave: (personId: string, hours: number) => Promise<void>;
}) {
  const [value, setValue] = useState(String(hours));
  function submit(event: FormEvent) {
    event.preventDefault();
    const number = Number(value);
    if (value.trim() === "" || !Number.isFinite(number) || number < 0 || number > 80) return;
    void onSave(personId, number);
  }
  return (
    <form className="spare-row" onSubmit={submit}>
      <label className="field field-inline">
        <span className="field-label">{name}</span>
        <input
          type="number"
          min={0}
          max={80}
          step="0.5"
          value={value}
          disabled={disabled}
          onChange={(event) => setValue(event.target.value)}
          data-testid={`spare-${personId}`}
        />
      </label>
      <span className="muted">hours a week</span>
      <button type="submit" className="button button-small button-quiet" disabled={disabled} data-testid={`save-spare-${personId}`}>
        Save
      </button>
    </form>
  );
}
