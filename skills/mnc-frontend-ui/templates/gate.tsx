// MNC gate (React). One gate per guarded route. It decides what to show; the server decides what is allowed.
// Closed by default: the page is drawn only when the answer is "allowed". Give the page as a function or a lazy
// component, so its code and data are not loaded before that.
import { useEffect, type ReactNode } from "react";

export type Access = "checking" | "signed-out" | "no-access" | "failed" | "allowed";

/** The way back after sign-in. Only a path on this site is accepted, so a link cannot send people somewhere else. */
export function safeReturn(path: string | null | undefined, origin: string, fallback = "/"): string {
  if (!path || !path.startsWith("/")) return fallback;
  try {
    const url = new URL(path, origin);
    return url.origin === new URL(origin).origin ? url.pathname + url.search + url.hash : fallback;
  } catch {
    return fallback;
  }
}

export interface GateProps {
  access: Access;
  /** The loading outline of this page. */
  outline: ReactNode;
  /** Says who can give access. */
  noAccess: ReactNode;
  /** Says the check did not work, with a way to try again. */
  failed: ReactNode;
  /** Goes to sign-in. Pass the current path along, and read it back with safeReturn. */
  onSignedOut: () => void;
  children: () => ReactNode;
}

export function Gate({ access, outline, noAccess, failed, onSignedOut, children }: GateProps) {
  useEffect(() => {
    if (access === "signed-out") onSignedOut();
  }, [access, onSignedOut]);

  switch (access) {
    case "allowed": return <>{children()}</>;
    case "no-access": return <>{noAccess}</>;
    case "failed": return <>{failed}</>;
    default: return <>{outline}</>; // checking, signed out, and any answer we do not know
  }
}
