"use client";

import { useSession, signOut } from "next-auth/react";
import Link from "next/link";
import { LogOut, User } from "lucide-react";

export default function UserMenu() {
  const { data: session, status } = useSession();

  if (status === "loading") return null;

  if (!session) {
    return (
      <div className="flex items-center gap-2">
        <Link
          href="/auth/signin"
          className="text-sm text-slate-400 hover:text-white transition-colors"
        >
          Sign in
        </Link>
        <Link
          href="/auth/signup"
          className="px-3 py-1.5 rounded-lg border border-slate-700 hover:border-slate-500 text-slate-300 hover:text-white text-sm transition-colors"
        >
          Sign up
        </Link>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-3">
      {/* Role badge */}
      <span
        className={`text-xs px-2 py-0.5 rounded-full border ${
          session.user.role === "paid"
            ? "border-blue-500/40 bg-blue-500/10 text-blue-300"
            : "border-slate-700 bg-slate-800 text-slate-400"
        }`}
      >
        {session.user.role}
      </span>

      {/* Name */}
      <div className="flex items-center gap-1.5 text-sm text-slate-300">
        <User size={14} />
        <span>{session.user.name}</span>
      </div>

      {/* Sign out */}
      <button
        onClick={() => signOut({ callbackUrl: "/" })}
        className="text-slate-500 hover:text-slate-300 transition-colors"
        title="Sign out"
      >
        <LogOut size={16} />
      </button>
    </div>
  );
}
