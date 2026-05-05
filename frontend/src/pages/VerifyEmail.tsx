import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import { Logo } from "../components/Logo";
import { Starfield } from "../components/Starfield";
import { verifyEmail } from "../lib/auth";

type VerifyStatus = "loading" | "success" | "error";

export function VerifyEmail() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") || "";

  const [status, setStatus] = useState<VerifyStatus>("loading");
  const [message, setMessage] = useState("Verifying your email...");

  useEffect(() => {
    const runVerification = async () => {
      if (!token) {
        setStatus("error");
        setMessage("Missing verification token.");
        return;
      }

      try {
        const data = await verifyEmail(token);
        setStatus("success");
        setMessage(data.message || "Email verified successfully.");
      } catch (err) {
        setStatus("error");
        setMessage(
          err instanceof Error
            ? err.message
            : "Email verification failed.",
        );
      }
    };

    runVerification();
  }, [token]);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="relative min-h-screen flex bg-gradient-to-b from-[#000d2e] to-[#000618]"
    >
      <Starfield />

      <div className="relative z-10 hidden md:flex flex-1 items-center justify-center p-12">
        <motion.div
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <Logo size="lg" variant="light" />
        </motion.div>
      </div>

      <div className="relative z-10 flex flex-1 items-center justify-center p-6 md:p-12">
        <motion.div
          initial={{ x: 20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="w-full max-w-md"
        >
          <div className="mb-8 flex justify-center md:hidden">
            <Logo size="md" variant="light" linkTo="/" />
          </div>

          <div className="rounded-2xl bg-[#F2F4F8] p-8 shadow-xl text-center">
            {status === "loading" && (
              <>
                <h1 className="mb-4 text-2xl font-bold text-[#000d2e]">
                  Verifying Email
                </h1>
                <p className="text-sm text-[#000d2e]/80">{message}</p>
              </>
            )}

            {status === "success" && (
              <>
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ delay: 0.1, type: "spring", stiffness: 200 }}
                  className="inline-flex items-center justify-center w-16 h-16 rounded-full border-2 border-[#000d2e] text-[#000d2e] mb-6"
                >
                  <svg
                    className="w-8 h-8"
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
                </motion.div>

                <h1 className="mb-2 text-2xl font-bold text-[#000d2e]">
                  Email Verified
                </h1>
                <p className="mb-8 text-sm text-[#000d2e]/80">{message}</p>

                <Link
                  to="/login"
                  className="inline-block w-full rounded-xl bg-[#000d2e] py-3.5 font-semibold text-white hover:bg-[#000618]"
                >
                  Go to Login
                </Link>
              </>
            )}

            {status === "error" && (
              <>
                <h1 className="mb-2 text-2xl font-bold text-[#000d2e]">
                  Verification Failed
                </h1>
                <p className="mb-8 text-sm text-red-500">{message}</p>

                <Link
                  to="/login"
                  className="inline-block w-full rounded-xl bg-[#000d2e] py-3.5 font-semibold text-white hover:bg-[#000618]"
                >
                  Back to Login
                </Link>
              </>
            )}
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}