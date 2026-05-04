import { useState, useCallback } from "react";
import { motion } from "framer-motion";
import type { ChatMessage } from "../types/chat";

interface MessageBubbleProps {
  message: ChatMessage;
  index: number;
}

export function MessageBubble({ message, index }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);

  const handleCopy = useCallback(async () => {
    const text = message.fileName
      ? `${message.fileName}\n${message.content}`
      : message.content;

    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }, [message.content, message.fileName]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.04 }}
      className={`flex w-full ${isUser ? "justify-end" : "justify-start"}`}
    >
      <div className={`max-w-[74%] ${isUser ? "" : "pl-1"}`}>
        <div
          className={`px-5 py-3 shadow-md ${
            isUser
              ? "rounded-[28px] rounded-br-[10px] bg-[#F2F4F8] text-[#000d2e]"
              : "rounded-[28px] rounded-bl-[10px] bg-[#DCE3EF] text-[#000d2e]"
          }`}
        >
          {message.fileName && (
            <p className="mb-1 text-xs font-medium text-[#000d2e]/60">
              {message.fileName}
            </p>
          )}

          <p className="whitespace-pre-wrap break-words text-[14px] font-medium leading-5">
            {message.content}
          </p>
        </div>

        {!isUser && (
          <div className="mt-2 flex items-center">
            <button
              type="button"
              onClick={handleCopy}
              className="rounded-lg p-1.5 text-white/75 transition hover:bg-white/10 hover:text-white"
              aria-label={copied ? "Copied" : "Copy"}
              title={copied ? "Copied!" : "Copy"}
            >
              {copied ? (
                <svg
                  className="h-4 w-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              ) : (
                <svg
                  className="h-4 w-4"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth={2}
                  viewBox="0 0 24 24"
                >
                  <rect x="4" y="4" width="12" height="12" rx="2" />
                  <rect x="8" y="8" width="12" height="12" rx="2" />
                </svg>
              )}
            </button>
          </div>
        )}
      </div>
    </motion.div>
  );
}
