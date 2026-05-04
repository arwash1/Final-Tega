export type MessageRole = "user" | "assistant";

export interface ChatMessage {
  id: string | number;
  role: MessageRole;
  content: string;
  timestamp: Date;
  fileName?: string;
}

export interface HistoryItem {
  id: string | number;
  title: string;
  timestampDisplay: string;
  messages: ChatMessage[];
}