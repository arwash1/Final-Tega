import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Sidebar } from "../components/Sidebar";
import { ChatInput } from "../components/ChatInput";
import { MessageBubble } from "../components/MessageBubble";
import type { ChatMessage, HistoryItem } from "../types/chat";
import { Starfield } from "../components/Starfield";
import {
  clearAllSessionData,
  getGuestMessageCount,
  getGuestToken,
  getStoredUserId,
  isGuestMode,
  setGuestMessageCount,
  setGuestToken,
} from "../lib/session";
import {
  addConversationMessage,
  createConversation,
  deleteConversation,
  getConversationMessages,
  listConversations,
  sendGuestMessage,
} from "../lib/auth";
import { formatHistoryTime } from "../utils/date";

const GUEST_MESSAGE_LIMIT = 5;

function generateId() {
  return Math.random().toString(36).slice(2) + Date.now();
}

function createHistoryTitle(text: string, fileName?: string) {
  if (fileName) {
    return fileName;
  }

  const trimmedText = text.trim();

  if (!trimmedText) {
    return "New chat";
  }

  return trimmedText.length > 30
    ? `${trimmedText.slice(0, 30)}...`
    : trimmedText;
}

function mapBackendMessageToChatMessage(message: {
  message_id: number;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}): ChatMessage {
  return {
    id: message.message_id,
    role: message.role,
    content: message.content,
    timestamp: new Date(message.created_at),
  };
}

function mapConversationToHistoryItem(item: {
  conversation_id: number;
  title: string;
  created_at: string;
}): HistoryItem {
  return {
    id: item.conversation_id,
    title: item.title,
    timestampDisplay: formatHistoryTime(item.created_at),
    messages: [],
  };
}

export function Home() {
  const navigate = useNavigate();

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [historyItems, setHistoryItems] = useState<HistoryItem[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<
    string | number | null
  >(null);

  const [inputValue, setInputValue] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isHistoryLoading, setIsHistoryLoading] = useState(false);

  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false);
  const [showGuestLimit, setShowGuestLimit] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  const isGuest = isGuestMode();
  const storedUserId = getStoredUserId();

  const loadUserHistory = useCallback(async () => {
    if (isGuest || !storedUserId) {
      return;
    }

    try {
      setIsHistoryLoading(true);
      const data = await listConversations(storedUserId);
      setHistoryItems(data.items.map(mapConversationToHistoryItem));
    } catch (error) {
      console.error("Failed to load conversations:", error);
    } finally {
      setIsHistoryLoading(false);
    }
  }, [isGuest, storedUserId]);

  useEffect(() => {
    loadUserHistory();
  }, [loadUserHistory]);

  const handleSend = useCallback(
    async (text: string, fileName?: string) => {
      const fileToSend = selectedFile;

      const userMessage: ChatMessage = {
        id: generateId(),
        role: "user",
        content: text,
        timestamp: new Date(),
        fileName,
      };

      setIsLoading(true);

      if (isGuest) {
        const currentGuestCount = getGuestMessageCount();

        if (currentGuestCount >= GUEST_MESSAGE_LIMIT) {
          setShowGuestLimit(true);
          setIsLoading(false);
          return;
        }

        setMessages((prev) => [...prev, userMessage]);

        try {
          const guestResponse = await sendGuestMessage(
            getGuestToken(),
            text,
            fileToSend,
          );

          if (guestResponse.guest_token) {
            setGuestToken(guestResponse.guest_token);
          }

          setGuestMessageCount(guestResponse.usage_count);

          if (guestResponse.limit_reached) {
            setShowGuestLimit(true);
            return;
          }

          const assistantMessage: ChatMessage = {
            id: generateId(),
            role: "assistant",
            content: guestResponse.assistant_response || "",
            timestamp: new Date(),
          };

          setMessages((prev) => [...prev, assistantMessage]);
          setInputValue("");
          setSelectedFile(null);
        } catch (error) {
          console.error("Failed to send guest message:", error);

          const assistantErrorMessage: ChatMessage = {
            id: generateId(),
            role: "assistant",
            content:
              error instanceof Error
                ? error.message
                : "Something went wrong. Please try again.",
            timestamp: new Date(),
          };

          setMessages((prev) => [...prev, assistantErrorMessage]);
        } finally {
          setIsLoading(false);
        }

        return;
      }

      if (!storedUserId) {
        setIsLoading(false);
        navigate("/login");
        return;
      }
setMessages((prev) => [...prev, userMessage]);
      try {
        let conversationId = currentConversationId;

        if (!conversationId) {
          const conversation = await createConversation(
            storedUserId,
            createHistoryTitle(text, fileName),
          );

          conversationId = conversation.conversation_id;
          setCurrentConversationId(conversationId);
        }

        await addConversationMessage(
          Number(conversationId),
          "user",
          text,
          fileToSend,
        );

        setInputValue("");
        setSelectedFile(null);

        const refreshedMessages = await getConversationMessages(
          Number(conversationId),
        );

        setMessages(refreshedMessages.items.map(mapBackendMessageToChatMessage));

        await loadUserHistory();
      } catch (error) {
        console.error("Failed to send message:", error);

        let errorMessage = "Text must be entirely in Arabic";

        if (error instanceof Error) {
          errorMessage = error.message;
        }

        const assistantErrorMessage: ChatMessage = {
          id: generateId(),
          role: "assistant",
          content: errorMessage,
          timestamp: new Date(),
        };

        setMessages((prev) => [...prev, assistantErrorMessage]);
      } finally {
        setIsLoading(false);
      }
    },
    [
      currentConversationId,
      isGuest,
      selectedFile,
      storedUserId,
      navigate,
      loadUserHistory,
    ],
  );

  const handleNewChat = useCallback(() => {
    setMessages([]);
    setInputValue("");
    setSelectedFile(null);
    setCurrentConversationId(null);
  }, []);

  const handleSelectHistory = useCallback(async (item: HistoryItem) => {
    try {
      setCurrentConversationId(item.id);
      const data = await getConversationMessages(Number(item.id));
      setMessages(data.items.map(mapBackendMessageToChatMessage));
    } catch (error) {
      console.error("Failed to load messages:", error);
    }
  }, []);

  const handleDeleteHistoryItem = useCallback(
    async (item: HistoryItem) => {
      if (isGuest) {
        setHistoryItems((prev) =>
          prev.filter((history) => history.id !== item.id),
        );

        if (currentConversationId === item.id) {
          setCurrentConversationId(null);
          setMessages([]);
        }

        return;
      }

      try {
        await deleteConversation(Number(item.id));

        setHistoryItems((prev) =>
          prev.filter((history) => history.id !== item.id),
        );

        if (currentConversationId === item.id) {
          setCurrentConversationId(null);
          setMessages([]);
        }
      } catch (error) {
        console.error("Failed to delete conversation:", error);
      }
    },
    [currentConversationId, isGuest],
  );

  const handleLogout = useCallback(() => {
    setShowLogoutConfirm(true);
  }, []);

  const confirmLogout = useCallback(() => {
    clearAllSessionData();
    setShowLogoutConfirm(false);
    navigate("/");
  }, [navigate]);

  useEffect(() => {
    if (showGuestLimit && !isGuest) {
      setShowGuestLimit(false);
    }
  }, [showGuestLimit, isGuest]);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="relative flex h-screen overflow-hidden bg-gradient-to-b from-[#000d2e] to-[#000618]"
    >
      <Starfield />

      {isSidebarOpen && (
        <Sidebar
          onNewChat={handleNewChat}
          onSelectHistoryItem={handleSelectHistory}
          onDeleteHistoryItem={handleDeleteHistoryItem}
          historyItems={historyItems}
          onLogout={handleLogout}
          isGuest={isGuest}
          onToggleSidebar={() => setIsSidebarOpen(false)}
        />
      )}

      <div className="relative z-10 flex min-w-0 flex-1 flex-col">
        {!isSidebarOpen && (
          <div className="absolute left-4 top-4 z-30">
            <button
              type="button"
              onClick={() => setIsSidebarOpen(true)}
              className="rounded-xl border border-white/15 bg-white/10 px-3 py-2 text-white backdrop-blur transition hover:bg-white/15"
              aria-label="Show sidebar"
              title="Show sidebar"
            >
              ☰
            </button>
          </div>
        )}

        <div className="flex-1 overflow-y-auto px-6 pt-24 pb-6 md:px-10">
          <div className="mx-auto w-full max-w-4xl space-y-6">
            {messages.map((msg, index) => (
              <MessageBubble key={msg.id} message={msg} index={index} />
            ))}
          </div>
        </div>

        <div className="px-6 pb-20 pt-3">
          <div className="mx-auto w-full max-w-4xl">
            <ChatInput
              value={inputValue}
              onChange={setInputValue}
              onSend={handleSend}
              file={selectedFile}
              onFileSelect={setSelectedFile}
              placeholder="Enter the text in Arabic"
              disabled={isLoading}
            />

            {messages.length === 0 && !isHistoryLoading && (
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="mt-3 text-center text-xs text-white/55"
              >
                Enter Arabic text or attach a .csv or .txt file to get started.
              </motion.p>
            )}
          </div>
        </div>
      </div>

      <AnimatePresence>
        {showLogoutConfirm && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
            onClick={() => setShowLogoutConfirm(false)}
          >
            <motion.div
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.95, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              className="w-full max-w-md rounded-2xl bg-[#F2F4F8] p-8 shadow-xl"
            >
              <h2 className="mb-4 text-center text-xl font-bold text-[#000d2e]">
                Are you sure you want to log out?
              </h2>

              <div className="flex flex-col gap-3">
                <motion.button
                  type="button"
                  whileHover={{ scale: 1.01 }}
                  whileTap={{ scale: 0.99 }}
                  onClick={confirmLogout}
                  className="w-full rounded-xl bg-[#000d2e] py-3 font-semibold text-white hover:bg-[#000618]"
                >
                  Yes
                </motion.button>

                <motion.button
                  type="button"
                  whileHover={{ scale: 1.01 }}
                  whileTap={{ scale: 0.99 }}
                  onClick={() => setShowLogoutConfirm(false)}
                  className="w-full rounded-xl border-2 border-[#000d2e]/30 py-3 font-semibold text-[#000d2e] hover:bg-[#000618]/5"
                >
                  No
                </motion.button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {showGuestLimit && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
          >
            <motion.div
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.95, opacity: 0 }}
              className="w-full max-w-md rounded-2xl bg-[#F2F4F8] p-8 text-center shadow-xl"
            >
              <h2 className="mb-2 text-xl font-bold text-[#000d2e]">
                You&apos;ve reached the limit for guest usage.
              </h2>

              <p className="mb-6 text-[#000d2e]/80">
                Please log in to continue
              </p>

              <button
                type="button"
                onClick={() => {
                  setShowGuestLimit(false);
                  navigate("/login");
                }}
                className="w-full rounded-xl bg-[#000d2e] py-3.5 font-semibold text-white hover:bg-[#000618]"
              >
                LOG IN
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}