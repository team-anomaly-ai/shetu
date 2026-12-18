// FILE:        frontend/src/components/InterviewPanel.tsx
// PURPOSE:     The MAP interview screen (board row T6): the employee answers a question in their own
//              words, the AI drafts duties from it, and the Role Map below updates. It always says
//              whether the reply is a recording (replay) or live.
// OWNER:       Tonni (board row T6); written by Maruf for her part
// DEPENDS ON:  src/api/client.ts (answerInterview); src/api/types.ts (Turn, InterviewReply, Duty);
//              src/session.tsx; src/components/ui.tsx
// USED BY:     src/pages/CasePage.tsx (the Map tab, for the employee of the case only)
// STATUS:      REAL. In replay mode a reply is a recording and the panel says so; with a live model (Groq,
//              SHETU_AI_MODE=live) the badge and the note say Live AI. Only the recorded example answers get a reply; anything else is a clear
//              "no recorded reply" message, never a made-up one.
// DATA:        What the employee types is sent with every request and is NOT stored by the server; only
//              duties that pass the rules are saved. The panel keeps the conversation in memory only.
//              Synthetic demo text only.
// SECURITY:    Only the employee of the case may answer; the server answers 403 for anyone else.
// AI NOTE:     The AI never confirms anything. `downgraded` lists "said" duties whose quote failed rule
//              R1: they are shown as questions, and the panel says why. The example answer exists so a
//              demo works in replay mode; it is labelled as an example and is plain text the employee
//              can edit. data-testid hooks: "interview-panel", "interview-answer", "interview-send",
//              "interview-example", "interview-mode".

import { useState } from "react";
import type { FormEvent } from "react";

import { ApiError, answerInterview } from "../api/client";
import type { Duty, InterviewReply, Turn } from "../api/types";
import { useSession } from "../session";
import { Badge, ErrorNote, Panel, PanelHeader } from "./ui";

const OPENING_QUESTION =
  "Tell me about your work in a normal week. What do you do that a colleague would not know how to do?";

/** One recorded answer that the replay adapter knows (backend/app/ai/fixtures/replay/synthetic_cases.json). */
const EXAMPLE_ANSWER =
  "Every morning I reconcile the POS cash receipts against the bank slips, and I approve emergency courier dispatches whenever regional branches run out of receipt rolls.";

/** The interview box. `onReply` receives the whole Role Map as the server now has it. */
export function InterviewPanel({ caseId, onReply }: { caseId: string; onReply: (duties: Duty[]) => void }) {
  const { sessionExpired } = useSession();
  const [turns, setTurns] = useState<Turn[]>([{ role: "assistant", text: OPENING_QUESTION }]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const [last, setLast] = useState<InterviewReply | null>(null);

  async function send(event: FormEvent) {
    event.preventDefault();
    const answer = text.trim();
    if (answer === "") return;
    const next: Turn[] = [...turns, { role: "employee", text: answer }];
    setBusy(true);
    setError(null);
    try {
      const reply = await answerInterview(caseId, next);
      setTurns([...next, { role: "assistant", text: reply.next_question }]);
      setText("");
      setLast(reply);
      onReply(reply.duties);
    } catch (caught: unknown) {
      const failure = caught instanceof ApiError ? caught : new ApiError(0, "unexpected_reply", "Something went wrong.");
      if (failure.status === 401) sessionExpired();
      else setError(failure);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Panel testId="interview-panel">
      <PanelHeader
        title="Interview"
        description="Answer in your own words, in English, Bangla or Banglish. The AI proposes duties from what you say. Nothing counts until you confirm it."
        actions={
          last !== null && (
            <Badge tone={last.mode === "live" ? "leaf" : "gold"} testId="interview-mode">
              {last.mode === "live" ? "Live AI" : "Recorded reply (replay)"}
            </Badge>
          )
        }
      />
      <ol className="turns" aria-label="The interview so far">
        {turns.map((turn, index) => (
          <li key={index} className={`turn turn-${turn.role}`}>
            <span className="turn-who">{turn.role === "assistant" ? "Shetu asks" : "You said"}</span>
            <p className="turn-text">{turn.text}</p>
          </li>
        ))}
      </ol>
      {last !== null && last.downgraded.length > 0 && (
        <p className="banner banner-crimson" data-testid="interview-downgraded">
          {last.downgraded.length === 1 ? "One duty was" : `${last.downgraded.length} duties were`} shown as a question, because the quote
          could not be found in your own words: {last.downgraded.join("; ")}.
        </p>
      )}
      <form className="interview-form" onSubmit={send}>
        <label className="field">
          <span className="field-label">Your answer</span>
          <textarea
            rows={4}
            value={text}
            disabled={busy}
            onChange={(event) => setText(event.target.value)}
            data-testid="interview-answer"
          />
        </label>
        <div className="interview-actions">
          <button type="submit" className="button button-primary" disabled={busy || text.trim() === ""} data-testid="interview-send">
            {busy ? "Reading your answer…" : "Send answer"}
          </button>
          <button
            type="button"
            className="button button-quiet"
            disabled={busy}
            onClick={() => setText(EXAMPLE_ANSWER)}
            data-testid="interview-example"
          >
            Use the recorded example answer
          </button>
        </div>
        <p className="muted interview-note">
          {last?.mode === "live"
            ? "A live AI model answers this interview. "
            : "When no live model is switched on, replies come from recordings and only the recorded example gets an answer. "}
          The server does not keep what you type; it keeps only the duties that pass the rules.
        </p>
        <ErrorNote message={error === null ? null : error.code === "replay_no_match" ? "There is no recorded reply for that answer. Use the recorded example answer." : error.detail} />
      </form>
    </Panel>
  );
}
