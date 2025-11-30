import { useRef, useEffect } from "react";
import { Message } from "../types/message";
import { MessageItem } from "./MessageItem";

interface MessagesListProps {
  readonly messages: readonly Message[];
}

export function MessagesList({ messages }: MessagesListProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  if (messages.length === 0) {
    return (
      <div className="flex h-full flex-col items-center justify-center py-12 text-center">
        <div className="mb-4 text-5xl">💬</div>
        <h2 className="mb-2 text-2xl font-semibold text-slate-900">
          Start a conversation
        </h2>
        <p className="text-slate-500">
          Ask me anything and I'll provide helpful responses.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {messages.map((message) => (
        <MessageItem key={message.id} message={message} />
      ))}
      <div ref={messagesEndRef} />
    </div>
  );
}
