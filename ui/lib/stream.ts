export interface StreamEvent {
  type: "status" | "token" | "patch" | "done" | "error" | "warning" | "validated" | "plan";
  text?: string;
  session_id?: string;
  snapshot_url?: string;
  is_patch?: boolean;
  files?: string[];
  chunks?: number;
}

/**
 * Async generator that reads SSE events from a streaming response.
 * Handles buffering, parsing, and the [DONE] sentinel.
 */
export async function* readStream(
  response: Response
): AsyncGenerator<StreamEvent> {
  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop()!;

    for (const line of lines) {
      if (!line.startsWith("data: ")) continue;
      const data = line.slice(6);
      if (data === "[DONE]") return;

      try {
        yield JSON.parse(data) as StreamEvent;
      } catch {
        // Skip malformed JSON lines
        continue;
      }
    }
  }

  // Process any remaining buffer
  if (buffer.startsWith("data: ")) {
    const data = buffer.slice(6);
    if (data && data !== "[DONE]") {
      try {
        yield JSON.parse(data) as StreamEvent;
      } catch {
        // Skip malformed
      }
    }
  }
}
