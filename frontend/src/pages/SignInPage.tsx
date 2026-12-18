// FILE:        frontend/src/pages/SignInPage.tsx
// PURPOSE:     The sign-in screen: one-click cards for the seeded demo accounts, and a user id and
//              password form. Both go through the real POST /api/login.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/session.tsx (signIn), src/demoAccounts.ts, src/api/client.ts (ApiError),
//              src/components/ArchLogo.tsx, Icon.tsx, ui.tsx
// USED BY:     src/App.tsx (route "/sign-in")
// STATUS:      REAL. Signs in against the backend (Maruf, T1); there is no sign-up.
// DATA:        Synthetic demo accounts only. The password is never stored or logged by the app.
// SECURITY:    A wrong user id and a wrong password give the same message, because the server
//              gives the same error for both (so nobody can find out which accounts exist).
// AI NOTE:     Layout follows the Congress build's sign-in (shetu-congress, apps/web sign-in/page.tsx):
//              a crimson panel on the left (wide screens only) and the form on the right. The
//              The picture under the slogan is src/components/SignInScene.tsx (also from Congress).
//              The Selenium tests (e2e/, Nazha) use data-testid "demo-<userId>" and "sign-in-submit".
//              After signing in, the app returns to the page the person first asked for
//              (location.state.from, set by SignedInLayout in src/App.tsx), or else opens their
//              case list (GET /api/cases).

import { useState, type FormEvent } from "react";
import { Navigate, useLocation, useNavigate } from "react-router";

import { ApiError } from "../api/client";
import type { LoginRequest } from "../api/types";
import { ArchLogo } from "../components/ArchLogo";
import { Icon } from "../components/Icon";
import { SignInScene } from "../components/SignInScene";
import { Avatar, ErrorNote } from "../components/ui";
import { DEMO_ACCOUNTS, DEMO_PASSWORD, ROLE_LABEL } from "../demoAccounts";
import { useSession } from "../session";

/** Where to go after signing in: back to the page that sent us here, or the case list ("/"). */
function destination(state: unknown): string {
  const from = (state as { from?: unknown } | null)?.from;
  // SECURITY: only paths inside this app ("/..."), never "//other-site" or a full URL.
  return typeof from === "string" && from.startsWith("/") && !from.startsWith("//") && from !== "/sign-in" ? from : "/";
}

/** The sign-in screen. Shows an error under the form if sign-in fails; never throws. */
export function SignInPage() {
  const { state, signIn } = useSession();
  const location = useLocation();
  const navigate = useNavigate();

  const [userId, setUserId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // Already signed in (for example after pressing Back): go straight on.
  if (state.status === "signed-in") {
    return <Navigate to={destination(location.state)} replace />;
  }

  async function attempt(credentials: LoginRequest) {
    setBusy(true);
    setError(null);
    try {
      await signIn(credentials);
      navigate(destination(location.state), { replace: true });
    } catch (caught: unknown) {
      setError(caught instanceof ApiError ? caught.detail : "Sign-in failed. Please try again.");
      setBusy(false);
    }
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (userId.trim() === "" || password === "") {
      setError("Enter a user id and a password.");
      return;
    }
    void attempt({ user_id: userId.trim(), password });
  }

  return (
    <div className="signin">
      <aside className="signin-aside">
        <div className="signin-aside-brand">
          <ArchLogo onDark className="signin-aside-logo" />
          <span className="signin-aside-name">
            Shetu <span className="brand-bangla">সেতু</span>
          </span>
        </div>
        <div className="signin-aside-copy">
          <p className="signin-slogan">
            Map the job. Hold the role. <span>Guard the return.</span>
          </p>
          <p className="signin-aside-text">
            Shetu keeps a job safe while its owner is on leave. It writes down the duties with their evidence, lets colleagues
            hold them, and helps the employee come back to a role that fits.
          </p>
        </div>
        <div className="signin-aside-bottom">
          <SignInScene />
          <p className="signin-aside-foot">Built for maternity leave. Works for any planned leave, and never asks why.</p>
        </div>
      </aside>

      <main className="signin-main" id="main">
        <div className="signin-box">
          <div className="signin-mobile-brand">
            <ArchLogo className="signin-mobile-logo" />
            <span>Shetu</span>
          </div>
          <h1 className="signin-title">Sign in to the demo workspace</h1>
          <p className="signin-lede">
            Choose a demo account. Each one sees only what their role allows, and every permission is checked on the server.
          </p>

          {state.status === "unreachable" && <ErrorNote message={state.detail} />}

          <section className="demo" aria-labelledby="demo-title">
            <h2 id="demo-title" className="sr-only">
              Demo accounts
            </h2>
            <ul className="demo-list">
              {DEMO_ACCOUNTS.map((account) => (
                <li key={account.userId}>
                  <button
                    type="button"
                    className="demo-account"
                    disabled={busy}
                    data-testid={`demo-${account.userId}`}
                    onClick={() => {
                      setUserId(account.userId);
                      setPassword(DEMO_PASSWORD);
                      void attempt({ user_id: account.userId, password: DEMO_PASSWORD });
                    }}
                  >
                    <Avatar name={account.name} />
                    <span className="demo-text">
                      <span className="demo-name">{account.name}</span>
                      <span className="demo-sees">
                        {ROLE_LABEL[account.role]} · {account.canSee}
                      </span>
                    </span>
                    <Icon name="arrow-right" className="demo-arrow" />
                  </button>
                </li>
              ))}
            </ul>
          </section>

          <p className="divider">or sign in with a user id</p>

          <form className="form" onSubmit={onSubmit} noValidate>
            <label className="field">
              <span className="field-label">User id</span>
              <input
                id="user-id"
                name="user_id"
                autoComplete="username"
                autoCapitalize="none"
                spellCheck={false}
                value={userId}
                onChange={(e) => setUserId(e.target.value)}
                disabled={busy}
              />
            </label>
            <label className="field">
              <span className="field-label">Password</span>
              <input
                id="password"
                name="password"
                type="password"
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                disabled={busy}
              />
            </label>
            <ErrorNote message={error} testId="sign-in-error" />
            <button type="submit" className="button button-primary" disabled={busy} data-testid="sign-in-submit">
              {busy && <Icon name="loader" className="spin" />}
              {busy ? "Signing in…" : "Sign in"}
            </button>
          </form>
          <p className="signin-foot">
            Synthetic demo data. Every person here is invented. The demo password is <span className="mono">{DEMO_PASSWORD}</span>.
          </p>
        </div>
      </main>
    </div>
  );
}
