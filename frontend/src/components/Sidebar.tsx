import { useState } from "react";
import { Link } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Logo } from "./Logo";
import type { HistoryItem } from "../types/chat";
import { getStoredUser } from "../lib/session";

interface SidebarProps {
  onNewChat: () => void;
  onSelectHistoryItem: (item: HistoryItem) => void;
  onDeleteHistoryItem: (item: HistoryItem) => void;
  historyItems: HistoryItem[];
  onLogout: () => void;
  isGuest: boolean;
  onToggleSidebar: () => void;
}

export function Sidebar({
  onNewChat,
  onSelectHistoryItem,
  onDeleteHistoryItem,
  historyItems,
  onLogout,
  isGuest,
  onToggleSidebar,
}: SidebarProps) {
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);

  const storedUser = isGuest ? null : getStoredUser();
  const userName = storedUser?.name || null;

  return (
    <aside className="w-72 min-h-full flex shrink-0 flex-col bg-[#F2F4F8] rounded-r-2xl border border-[#000d2e]/10 border-l-0">
      <div className="flex items-center justify-between border-b border-[#000d2e]/10 p-4">
        <Logo size="xs" variant="dark" source="blue" linkTo="/" />

        <button
          type="button"
          onClick={onToggleSidebar}
          className="rounded-lg p-2 text-[#000d2e]/70 transition hover:bg-[#000d2e]/10 hover:text-[#000d2e]"
          aria-label="Hide sidebar"
          title="Hide sidebar"
        >
          ☰
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-3">
        <motion.button
          type="button"
          onClick={onNewChat}
          whileHover={{ scale: 1.01 }}
          whileTap={{ scale: 0.99 }}
          className="mb-3 flex w-full items-center gap-3 rounded-2xl bg-[#000d2e] px-4 py-4 text-left text-white"
        >
          <svg
            className="h-5 w-5 shrink-0"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 5v14M5 12h14"
            />
          </svg>
          <span className="text-base font-medium">New chat</span>
        </motion.button>

        <motion.button
          type="button"
          onClick={() => setIsHistoryOpen((prev) => !prev)}
          whileHover={{ scale: 1.01 }}
          whileTap={{ scale: 0.99 }}
          className="flex w-full items-center justify-between rounded-2xl border border-[#000d2e]/10 bg-[#E8EAF0] px-4 py-4 text-left text-[#000d2e]"
        >
          <div className="flex items-center gap-3">
            <svg
              className="h-5 w-5 shrink-0"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <span className="text-base font-medium">History</span>
          </div>

          <motion.svg
            animate={{ rotate: isHistoryOpen ? 180 : 0 }}
            transition={{ duration: 0.2 }}
            className="h-5 w-5 shrink-0 text-[#000d2e]/60"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="m19 9-7 7-7-7"
            />
          </motion.svg>
        </motion.button>

        <AnimatePresence initial={false}>
          {isHistoryOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0, marginTop: 0 }}
              animate={{ opacity: 1, height: "auto", marginTop: 12 }}
              exit={{ opacity: 0, height: 0, marginTop: 0 }}
              className="overflow-hidden"
            >
              <div className="space-y-2">
                {isGuest ? (
                  <div className="rounded-2xl border border-[#000d2e]/10 bg-white/60 p-4">
                    <p className="text-sm font-medium text-[#000d2e]">
                      Log in to view your history.
                    </p>
                    <p className="mt-1 text-xs text-[#000d2e]/65">
                      Your previous conversations are available for signed-in
                      users.
                    </p>
                  </div>
                ) : historyItems.length > 0 ? (
                  historyItems.map((item) => (
                    <div
                      key={item.id}
                      className="rounded-2xl px-3 py-3 transition hover:bg-[#E8EAF0]"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <button
                          type="button"
                          onClick={() => {
                            onSelectHistoryItem(item);
                            setIsHistoryOpen(false);
                          }}
                          className="min-w-0 flex-1 text-left"
                        >
                          <p className="truncate text-sm font-medium text-[#000d2e]">
                            {item.title}
                          </p>
                          <p className="mt-1 text-xs text-[#000d2e]/55">
                            {item.timestampDisplay}
                          </p>
                        </button>

                        <button
                          type="button"
                          onClick={() => onDeleteHistoryItem(item)}
                          className="rounded-lg p-2 text-[#000d2e]/55 transition hover:bg-[#000d2e]/10 hover:text-red-600"
                          aria-label="Delete history item"
                          title="Delete"
                        >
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
                              d="M6 7h12M9 7V5a1 1 0 011-1h4a1 1 0 011 1v2m-8 0l1 12a1 1 0 001 1h6a1 1 0 001-1l1-12"
                            />
                          </svg>
                        </button>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="rounded-2xl border border-[#000d2e]/10 bg-white/60 p-4">
                    <p className="text-sm font-medium text-[#000d2e]">
                      No history yet.
                    </p>
                    <p className="mt-1 text-xs text-[#000d2e]/65">
                      Your conversations will appear here after you start
                      chatting.
                    </p>
                  </div>
                )}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="border-t border-[#000d2e]/10 p-4">
        {userName ? (
          <div className="mb-3 flex items-center justify-between gap-2 rounded-xl bg-white/60 px-3 py-2">
            <div className="min-w-0">
              <p className="truncate text-sm text-[#000d2e]">{userName}</p>
            </div>

            <button
              type="button"
              onClick={onLogout}
              className="rounded-lg p-2 text-[#000d2e]/60 transition hover:bg-[#000d2e]/10 hover:text-[#000d2e]"
              aria-label="Log out"
              title="Log out"
            >
              <svg
                className="h-5 w-5"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M17 16l4-4m0 0-4-4m4 4H9m4 8H7a2 2 0 01-2-2V6a2 2 0 012-2h6"
                />
              </svg>
            </button>
          </div>
        ) : (
          <Link
            to="/login"
            className="block w-full rounded-2xl bg-[#000d2e] py-4 text-center text-base font-medium text-white transition hover:bg-[#000618]"
          >
            LOG IN
          </Link>
        )}
      </div>
    </aside>
  );
}