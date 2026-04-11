"use client";

import Link from "next/link";
import { useState } from "react";
import { Menu, X } from "lucide-react";
import UserMenu from "@/components/auth/UserMenu";

export default function Navbar() {
  const [open, setOpen] = useState(false);

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 border-b border-slate-800 bg-[#0a0f1e]/90 backdrop-blur-sm">
      <div className="mx-auto max-w-7xl px-6 py-4 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white font-bold text-sm">
            B
          </div>
          <span className="font-semibold text-white tracking-tight">
            Bethlehem AI
          </span>
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-8 text-sm text-slate-400">
          <Link href="/#solutions" className="hover:text-white transition-colors">
            Solutions
          </Link>
          <Link href="/#about" className="hover:text-white transition-colors">
            About
          </Link>
          <Link href="/#contact" className="hover:text-white transition-colors">
            Contact
          </Link>
        </div>

        {/* CTA + user */}
        <div className="hidden md:flex items-center gap-3">
          <UserMenu />
          <Link
            href="/docassistant"
            className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium transition-colors"
          >
            Try DocAssistant
          </Link>
        </div>

        {/* Mobile menu toggle */}
        <button
          className="md:hidden text-slate-400 hover:text-white"
          onClick={() => setOpen(!open)}
        >
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="md:hidden border-t border-slate-800 bg-[#0a0f1e] px-6 py-4 flex flex-col gap-4 text-sm text-slate-300">
          <Link href="/#solutions" onClick={() => setOpen(false)}>Solutions</Link>
          <Link href="/#about" onClick={() => setOpen(false)}>About</Link>
          <Link href="/#contact" onClick={() => setOpen(false)}>Contact</Link>
          <Link
            href="/docassistant"
            className="px-4 py-2 rounded-lg bg-blue-600 text-white text-center font-medium"
            onClick={() => setOpen(false)}
          >
            Try DocAssistant
          </Link>
        </div>
      )}
    </nav>
  );
}
