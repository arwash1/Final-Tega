import { useEffect, useRef } from 'react';
import { motion } from "framer-motion";
import { FileUploadPreview } from "./FileUploadPreview";

const ACCEPTED_FILE_TYPES = ".csv,.txt";

interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onSend: (text: string, fileName?: string) => void;
  file: File | null;
  onFileSelect: (file: File | null) => void;
  placeholder?: string;
  disabled?: boolean;
}

export function ChatInput({
  value,
  onChange,
  onSend,
  file,
  onFileSelect,
  placeholder = "Enter the text in Arabic",
  disabled = false,
}: ChatInputProps) {
  
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  useEffect(() => {
  const textarea = textareaRef.current;
  if (!textarea) return;

  textarea.style.height = '0px';
textarea.style.height = `${Math.min(textarea.scrollHeight, 120)}px`;
}, [value]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (trimmed || file) {
      onSend(trimmed || "File uploaded", file?.name);
      onChange("");
      onFileSelect(null);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (!selected) return;
    const ext = selected.name.split(".").pop()?.toLowerCase();
    if (ext === "csv" || ext === "txt") {
      onFileSelect(selected);
    }
    e.target.value = "";
  };

  const openFilePicker = () => fileInputRef.current?.click();

  return (
    <form onSubmit={handleSubmit} className="w-full">
      {file && (
        <div className="mb-2 flex justify-start">
          <FileUploadPreview
            fileName={file.name}
            onRemove={() => onFileSelect(null)}
          />
        </div>
      )}
      <div className="flex items-center gap-3 rounded-[100px] border border-white/10 bg-[#F2F4F8] px-4 py-3 shadow-xl">
        {" "}
        <input
          ref={fileInputRef}
          type="file"
          accept={ACCEPTED_FILE_TYPES}
          onChange={handleFileChange}
          className="hidden"
          aria-hidden
        />
        <button
          type="button"
          onClick={openFilePicker}
          disabled={disabled}
          className="p-2 rounded-xl text-[#000d2e]/70 hover:bg-[#000618]/10 hover:text-[#000d2e] focus:outline-none focus:ring-2 focus:ring-[#000d2e]/30 transition-colors"
          aria-label="Attach file"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.414a2 2 0 00-2.828-2.828L9 10.172 7.828 9l6.586-6.586a4 4 0 115.656 5.656l-6.586 6.586a4 4 0 01-5.656 0L4 11"
            />
          </svg>
        </button>
     <textarea
  ref={textareaRef}
  value={value}
  onChange={(e) => onChange(e.target.value)}
  placeholder={placeholder}
  disabled={disabled}
  rows={1}
className="flex-1 min-h-[28px] max-h-[120px] resize-none overflow-y-auto bg-transparent px-1 py-2.5 pr-20 text-[15px] leading-7 text-[#000d2e] placeholder:text-[#000d2e]/45 focus:outline-none [scrollbar-width:none] [-ms-overflow-style:none]"
onKeyDown={(e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }}
/>
        <motion.button
          type="submit"
          disabled={disabled && !file}
          whileHover={{ scale: 1.03 }}
          whileTap={{ scale: 0.98 }}
          className="flex h-12 w-20 items-center justify-center rounded-full bg-[#000d2e] text-white shadow-md transition hover:bg-[#000618] disabled:cursor-not-allowed disabled:opacity-50"
          aria-label="Send message"
          title="Send"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
            />
          </svg>
        </motion.button>
      </div>
    </form>
  );
}
