import { motion } from 'framer-motion';

interface FileUploadPreviewProps {
  fileName: string;
  onRemove: () => void;
}

export function FileUploadPreview({ fileName, onRemove }: FileUploadPreviewProps) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.9 }}
      className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#F2F4F8] text-[#000d2e] text-sm font-medium shadow-sm"
    >
      <span className="truncate max-w-[180px]">{fileName}</span>
      <button
        type="button"
        onClick={onRemove}
        className="text-[#000d2e]/70 hover:text-[#000d2e] focus:outline-none focus:ring-2 focus:ring-[#000d2e]/30 rounded p-0.5"
        aria-label="Remove file"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </motion.div>
  );
}
