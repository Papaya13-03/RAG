import { useState, useCallback } from "react";
import { Message } from "../types/message";
import { useStreamingChat } from "./useStreamingChat";

export function useChatMessages() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const { handleStreamResponse } = useStreamingChat({
    onMessageUpdate: (id, content) => {
      setMessages((prev) =>
        prev.map((msg) => (msg.id === id ? { ...msg, content } : msg))
      );
    },
    onStreamEnd: (id) => {
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === id ? { ...msg, isStreaming: false } : msg
        )
      );
    },
  });

  const sendMessage = useCallback(
    async (message: string) => {
      if (!message.trim() || isLoading) return;

      const userMessage: Message = {
        id: Date.now().toString(),
        content: message,
        role: "user",
      };

      setMessages((prev) => [...prev, userMessage]);
      setInputValue("");
      setIsLoading(true);

      const assistantId = (Date.now() + 1).toString();
      setMessages((prev) => [
        ...prev,
        {
          id: assistantId,
          content: "",
          role: "assistant",
          isStreaming: true,
        },
      ]);

      try {
        const backendUrl =
          process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const response = await fetch(`${backendUrl}/api/chat`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ message }),
        });

        if (!response.ok) throw new Error("API request failed");

        await handleStreamResponse(response, assistantId);
      } catch (error) {
        console.error("Error:", error);
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantId
              ? {
                  ...msg,
                  content:
                    "Sorry, there was an error processing your message.",
                  isStreaming: false,
                }
              : msg
          )
        );
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading, handleStreamResponse]
  );

  return {
    messages,
    inputValue,
    setInputValue,
    isLoading,
    sendMessage,
  };
}
