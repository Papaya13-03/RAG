export function ChatHeader() {
  return (
    <div className="border-b border-slate-200 bg-white shadow-sm">
      <div className="mx-auto flex max-w-4xl items-center justify-between px-4 py-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">RAG Chatbot</h1>
          <p className="text-sm text-slate-500">Powered by Du</p>
        </div>
      </div>
    </div>
  );
}
