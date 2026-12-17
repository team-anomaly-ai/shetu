// FILE:        frontend/src/components/DutyCard.tsx
// PURPOSE:     One duty on the Role Map: its title, where the evidence for it comes from (said,
//              documented or suggested), whether a person has confirmed it, and the hours.
//              Shows AGENTS.md rule 1 on screen: every duty has evidence, and a guess stays a question.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/api/types.ts (Duty); src/components/ui.tsx (Badge); src/components/Icon.tsx
// USED BY:     src/pages/CasePage.tsx
// STATUS:      REAL. The card is read-only; the confirm, dismiss and hours controls (T6) are passed in as
//              `children` (src/components/DutyControls.tsx).
// DATA:        Shows duty text from the API. A "said" quote is the employee's own words (synthetic).
// CONTRACT:    docs/API-CONTRACT.md section 1, "Duty": evidence_type and confirmation are separate
//              fields and are shown separately; hours_per_week null means unknown, never 0.
// AI NOTE:     Badge colours follow the Congress build: said = leaf, documented = gold, suggested =
//              crimson. Confirmation is a second badge. Never show a "suggested" duty as a fact, and
//              keep the Selenium hooks (data-testid "duty-<id>", data-evidence) that e2e/ (Nazha) uses.

import type { ReactNode } from "react";

import type { Confirmation, Duty, EvidenceType } from "../api/types";
import { Icon } from "./Icon";
import type { IconName } from "./Icon";
import { Badge } from "./ui";
import type { Tone } from "./ui";

/** The label, colour, icon and one-line meaning of each evidence type. */
export const EVIDENCE: Record<EvidenceType, { label: string; tone: Tone; icon: IconName; meaning: string }> = {
  said: { label: "Said", tone: "leaf", icon: "quote", meaning: "The employee said it. Their exact words are kept as evidence." },
  documented: { label: "Documented", tone: "gold", icon: "file-text", meaning: "It is in the job description. The line is kept as evidence." },
  suggested: { label: "Suggested", tone: "crimson", icon: "sparkles", meaning: "An AI guess. It stays a question until a person confirms it." },
};

const CONFIRMATION: Record<Confirmation, { label: string; tone: Tone }> = {
  pending: { label: "Waiting for confirmation", tone: "gold" },
  confirmed: { label: "Confirmed", tone: "leaf" },
  dismissed: { label: "Dismissed", tone: "neutral" },
};

/** The evidence label with its icon. */
export function EvidenceBadge({ type }: { type: EvidenceType }) {
  const evidence = EVIDENCE[type];
  return (
    <Badge tone={evidence.tone}>
      <Icon name={evidence.icon} size={12} />
      {evidence.label}
    </Badge>
  );
}

/** The evidence itself: the quote, the job description line, or the open question. */
function EvidenceDetail({ duty }: { duty: Duty }) {
  switch (duty.evidence_type) {
    case "said":
      // A "said" duty always has a quote (rule R1 checks it on the server). If it is missing,
      // say so instead of showing the duty as if it were backed by words.
      return duty.quote ? (
        // AI NOTE: no lang attribute: a quote may be English, Bangla script or Banglish, and the API
        // does not say which. The font stack in styles.css covers Bangla script.
        <blockquote className="duty-quote">{duty.quote}</blockquote>
      ) : (
        <p className="duty-note duty-note-alert">The quote for this duty is missing.</p>
      );
    case "documented":
      return (
        <p className="duty-note">
          From the job description,{" "}
          {duty.source_line_id ? <span className="mono">line {duty.source_line_id}</span> : "line not given"}.
        </p>
      );
    case "suggested":
      return (
        <p className="duty-note duty-note-question">
          Is this part of the role? The AI suggested it. It does not count until the employee confirms it.
        </p>
      );
  }
}

/** One duty row. `duty` comes straight from GET /api/cases/{id}. `children` is the controls row (DutyControls). */
export function DutyCard({ duty, children }: { duty: Duty; children?: ReactNode }) {
  const confirmation = CONFIRMATION[duty.confirmation];
  const hours = duty.hours_per_week === null ? "Hours unknown" : `${duty.hours_per_week} h/wk`;

  return (
    <div className="duty" data-testid={`duty-${duty.id}`} data-evidence={duty.evidence_type}>
      <div className="duty-head">
        <h3 className="duty-title">{duty.title}</h3>
        <EvidenceBadge type={duty.evidence_type} />
        <Badge tone={confirmation.tone}>{confirmation.label}</Badge>
        <span className="duty-hours">{hours}</span>
      </div>
      <EvidenceDetail duty={duty} />
      {children}
    </div>
  );
}
