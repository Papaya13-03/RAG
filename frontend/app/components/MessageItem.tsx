import { Message } from "../types/message";

interface MessageItemProps {
  readonly message: Message;
}

export function MessageItem({ message }: MessageItemProps) {
  return (
    <div
      className={`flex ${
        message.role === "user" ? "justify-end" : "justify-start"
      }`}
    >
      <div
        className={`max-w-2xl rounded-lg px-4 py-3 ${
          message.role === "user"
            ? "bg-blue-600 text-white rounded-br-none"
            : "bg-white text-slate-900 shadow-sm border border-slate-200 rounded-bl-none"
        }`}
      >
        <p className="whitespace-pre-wrap text-sm leading-relaxed">
          {message.content}
          {message.isStreaming && (
            <span className="inline-block ml-1 w-2 h-4 bg-current animate-pulse">
              ▌
            </span>
          )}
        </p>
      </div>
    </div>
  );
}
