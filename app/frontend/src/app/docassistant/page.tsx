"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeft, FileSearch } from "lucide-react";
import FileUpload from "@/components/docassistant/FileUpload";
import ChatWindow from "@/components/docassistant/ChatWindow";
import UserMenu from "@/components/auth/UserMenu";

export default function DocAssistantPage() {
  const [source, setSource] = useState<string | null>(null);

  return (
    <div className="flex flex-col h-screen bg-[#0a0f1e]">
      {/* Top bar */}
      <header className="flex items-center gap-4 px-6 py-4 border-b border-slate-800">
        <Link
          href="/"
          className="text-slate-500 hover:text-slate-300 transition-colors"
        >
          <ArrowLeft size={18} />
        </Link>
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500 to-cyan-400 flex items-center justify-center">
            <FileSearch size={14} className="text-white" />
          </div>
          <span className="text-white font-semibold text-sm">DocAssistant</span>
        </div>
        {source && (
          <span className="text-xs text-slate-500 border border-slate-700 rounded-full px-3 py-1 truncate max-w-xs">
            {source.split("/").pop()}
          </span>
        )}
        <div className="ml-auto">
          <UserMenu />
        </div>
      </header>

      {/* Main area */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left panel — upload */}
        <aside className="w-72 flex-shrink-0 border-r border-slate-800 p-6 flex flex-col gap-6">
          <div>
            <h2 className="text-sm font-semibold text-slate-300 mb-1">
              Upload document
            </h2>
            <p className="text-xs text-slate-500 mb-4">
              Ingest a file to start asking questions.
            </p>
            <FileUpload onIngested={setSource} />
          </div>

          {source && (
            <div className="rounded-xl bg-slate-800/50 border border-slate-700 p-4 text-xs text-slate-400">
              <p className="font-medium text-slate-300 mb-1">Ready to chat</p>
              <p>Ask anything about the document. Follow-up questions use full conversation context.</p>
            </div>
          )}
        </aside>

        {/* Right panel — chat */}
        <main className="flex-1 overflow-hidden">
          {source ? (
            <ChatWindow source={source} />
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-slate-600 gap-3">
              <FileSearch size={40} className="text-slate-700" />
              <p className="text-sm">Upload a document to get started</p>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
