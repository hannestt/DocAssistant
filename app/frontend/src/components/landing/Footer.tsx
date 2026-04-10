export default function Footer() {
  return (
    <footer className="border-t border-slate-800 py-10 px-6 text-center text-sm text-slate-600">
      <div className="mx-auto max-w-7xl flex flex-col md:flex-row items-center justify-between gap-4">
        <span>© {new Date().getFullYear()} Bethlehem AI Solutions. All rights reserved.</span>
        <span className="text-slate-700">Powered by LangGraph · FastAPI · Next.js</span>
      </div>
    </footer>
  );
}
