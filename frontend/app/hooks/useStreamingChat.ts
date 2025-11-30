interface UseStreamingChatProps {
  readonly onMessageUpdate: (id: string, content: string) => void;
  readonly onStreamEnd: (id: string) => void;
}

export function useStreamingChat({
  onMessageUpdate,
  onStreamEnd,
}: UseStreamingChatProps) {
  const handleStreamResponse = async (
    response: Response,
    assistantId: string
  ) => {
    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) throw new Error("No response body");

    let assistantContent = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value, { stream: true });
      const lines = chunk.split("\n").filter(Boolean);

      for (const line of lines) {
        try {
          const json = JSON.parse(line);

          if (json.type === "text") {
            assistantContent += json.content;
            onMessageUpdate(assistantId, assistantContent);
          } else if (json.type === "end") {
            onStreamEnd(assistantId);
          }
        } catch {
          // Ignore JSON parse errors
        }
      }
    }
  };

  return { handleStreamResponse };
}
