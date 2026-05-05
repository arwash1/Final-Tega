import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Logo } from "../components/Logo";
import { Starfield } from "../components/Starfield";
import {
  clearGuestMessageCount,
  clearGuestToken,
  clearSessionMode,
  setSessionMode,
  clearStoredUser,
  setGuestMessageCount,
  setGuestToken,
} from "../lib/session";
import { startGuestSession } from "../lib/auth";

export function Landing() {
  const navigate = useNavigate();

  const handleGuestMode = async () => {
    clearStoredUser();
    clearGuestMessageCount();
    clearGuestToken();

    try {
      const guestSession = await startGuestSession();
      setGuestToken(guestSession.guest_token);
      setGuestMessageCount(guestSession.usage_count);
    } catch (error) {
      console.error("Failed to start guest session:", error);
    }

    setSessionMode("guest");
    navigate("/home");
  };

  const handleLoginClick = () => {
    clearSessionMode();
    clearGuestMessageCount();
    clearGuestToken();
    clearStoredUser();
    navigate("/login");
  };

  return (
    <motion.main
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.3 }}
      className="relative min-h-screen flex flex-col items-center justify-center bg-gradient-to-b from-[#000d2e] to-[#000618] px-4"
    >
      <Starfield />

      <div className="relative z-10 text-center max-w-4xl w-full flex flex-col items-center justify-center">
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.1, duration: 0.4 }}
        >
          <Logo size="lg" variant="light" className="block mb-6" />
        </motion.div>

        <motion.p
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.2, duration: 0.4 }}
          className="text-white/90 text-sm md:text-base lg:text-lg mb-10 leading-relaxed font-serif whitespace-nowrap"
          style={{ fontFamily: "'Lora', Georgia, 'Times New Roman', serif" }}
        >
          Translate your texts from Arabic to English easily and quickly with{" "}
          <span className="italic text-[#F5F2EB]">Tega</span>
        </motion.p>

        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.3, duration: 0.4 }}
          className="flex flex-col sm:flex-row items-center gap-4 justify-center"
        >
          <motion.button
            type="button"
            onClick={handleLoginClick}
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.98 }}
            className="inline-block min-w-[200px] px-12 py-2.5 rounded-full bg-white text-[#000d2e] font-semibold text-sm hover:bg-white/95 transition-colors shadow-sm text-center"
          >
            Log in
          </motion.button>

          <span className="text-white/70 text-sm font-medium">or</span>

          <motion.button
            type="button"
            onClick={handleGuestMode}
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.98 }}
            className="min-w-[200px] px-12 py-2.5 rounded-full bg-transparent text-white font-semibold text-sm border-2 border-white hover:bg-white/10 transition-colors"
          >
            Guest Mode
          </motion.button>
        </motion.div>
      </div>
    </motion.main>
  );
}