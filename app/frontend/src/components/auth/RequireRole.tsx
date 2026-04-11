"use client";

import { useSession } from "next-auth/react";

interface Props {
  role: "paid";
  fallback?: React.ReactNode;
  children: React.ReactNode;
}

/**
 * Gate component — renders children only if the user has the required role.
 * Guests see the fallback (or nothing) instead.
 *
 * Usage:
 *   <RequireRole role="paid">
 *     <PaidFeature />
 *   </RequireRole>
 */
export default function RequireRole({ role, fallback = null, children }: Props) {
  const { data: session } = useSession();
  if (session?.user?.role === role) return <>{children}</>;
  return <>{fallback}</>;
}
