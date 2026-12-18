// FILE:        frontend/src/components/AppShell.tsx
// PURPOSE:     The frame around every signed-in screen: a sidebar (brand, navigation, a short note on
//              how Shetu decides, and the signed-in person with Sign out), a top bar with the
//              "Synthetic demo data" chip, and the page itself.
// OWNER:       Tonni (board row T2)
// DEPENDS ON:  src/session.tsx (useSession for sign-out); src/demoAccounts.ts (ROLE_LABEL);
//              src/components/ArchLogo.tsx, Icon.tsx, ui.tsx; src/styles.css ("app shell")
// USED BY:     src/App.tsx (SignedInLayout draws it once the person is signed in)
// STATUS:      REAL
// DATA:        Shows the signed-in person's name and role. Synthetic demo people only.
// AI NOTE:     The layout follows the Congress build (shetu-congress, apps/web app-sidebar.tsx and the
//              workspace layout): a crimson sidebar with the bridge picture, as on the live Congress app.
//              Only managers and HR see Overview and People (the server decides; this is not security).
//              The picture is src/components/BridgeIllustration.tsx. On a wide screen the sidebar is a column; below 1024px it becomes a
//              brand row, an account row and a tab strip (the picture and the note are hidden there), so the name and Sign out stay visible on a
//              phone. The Selenium tests (e2e/, Nazha) rely on data-testid "signed-in-name" and
//              "sign-out": keep both, and keep them visible at every width.

import { NavLink, Outlet, useLocation } from "react-router";

import type { User } from "../api/types";
import { ROLE_LABEL } from "../demoAccounts";
import { useSession } from "../session";
import { ArchLogo } from "./ArchLogo";
import { BridgeIllustration } from "./BridgeIllustration";
import { Icon } from "./Icon";
import { Avatar } from "./ui";

/** Draw the sidebar, the top bar and the current screen (through <Outlet />) for the signed-in `user`. */
export function AppShell({ user }: { user: User }) {
  const { signOut } = useSession();
  // "Leaves" stays lit on a case page, which sits under it. NavLink alone would light it everywhere.
  const { pathname } = useLocation();
  const leavesActive = pathname === "/" || pathname.startsWith("/cases");

  return (
    <div className="app">
      <aside className="sidebar">
        <NavLink to="/" className="sidebar-brand" aria-label="Shetu, all leave cases">
          <ArchLogo onDark className="brand-arch" />
          <span className="brand-name">
            Shetu <span className="brand-bangla">সেতু</span>
          </span>
        </NavLink>

        <nav className="sidebar-nav" aria-label="Workspace">
          {(user.role === "manager" || user.role === "hr") && (
            <NavLink to="/overview" className={({ isActive }) => `nav-item${isActive ? " is-active" : ""}`}>
              <Icon name="layout-dashboard" />
              <span>Overview</span>
            </NavLink>
          )}
          <NavLink to="/" className={`nav-item${leavesActive ? " is-active" : ""}`}>
            <Icon name="calendar-range" />
            <span>Leaves</span>
          </NavLink>
          {(user.role === "manager" || user.role === "hr") && (
            <NavLink to="/people" className={({ isActive }) => `nav-item${isActive ? " is-active" : ""}`}>
              <Icon name="users" />
              <span>People</span>
            </NavLink>
          )}
        </nav>

        <div className="sidebar-foot">
          <BridgeIllustration className="sidebar-illustration" />
          <div className="sidebar-note">
            <p className="sidebar-note-title">
              <Icon name="shield-check" size={16} />
              How Shetu decides
            </p>
            <p>AI proposes, rules check, people decide. Shetu never asks why someone is away and never ranks people.</p>
          </div>
        </div>

        <div className="sidebar-account">
          <Avatar name={user.name} />
          <span className="account-text">
            <span className="account-name" data-testid="signed-in-name">
              {user.name}
            </span>
            <span className="account-role">{ROLE_LABEL[user.role]}</span>
          </span>
          <button type="button" className="icon-button" onClick={() => void signOut()} data-testid="sign-out" aria-label="Sign out">
            <Icon name="log-out" />
            <span className="icon-button-text">Sign out</span>
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="topbar">
          <span className="topbar-title">Leave planning</span>
          <span className="chip chip-gold">
            <span className="chip-dot" aria-hidden="true" />
            Synthetic demo data
          </span>
        </header>
        <main className="page" id="main">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
