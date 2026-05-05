import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Logo } from "../components/Logo";
import { Starfield } from "../components/Starfield";
import { forgotPassword } from "../lib/auth";
import { isValidEmail, EMAIL_ERROR } from "../utils/validation";

export function ForgotPassword() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [emailError, setEmailError] = useState("");
  const [serverError, setServerError] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setEmailError("");
    setServerError("");
    setMessage("");

    const emailValid = isValidEmail(email);

    if (!emailValid) {
      setEmailError(EMAIL_ERROR);
      return;
    }

    try {
      setSubmitting(true);

      const data = await forgotPassword(email);

      setMessage(data.message || "Reset request sent successfully.");
    } catch (err) {
      setServerError(
        err instanceof Error ? err.message : "Forgot password request failed",
      );
    } finally {
      setSubmitting(false);
    }
  };

  const inputBase =
    "w-full px-4 py-3 rounded-xl border bg-white text-[#000d2e] placeholder-[#000d2e]/50 focus:outline-none";
  const inputValid = "border-[#000d2e]/20";
  const inputInvalid = "border-red-500";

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

          <div className="rounded-2xl bg-[#F2F4F8] p-8 shadow-xl">
            <h1 className="mb-6 text-2xl font-bold text-[#000d2e]">
              Forgot Password
            </h1>

            {message ? (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-center"
              >
                <p className="mb-4 text-sm text-[#000d2e]/90">{message}</p>

                <button
                  type="button"
                  onClick={() => navigate("/login")}
                  className="w-full rounded-xl bg-[#000d2e] py-3.5 font-semibold text-white hover:bg-[#000618]"
                >
                  Back to Login
                </button>
              </motion.div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-5">
                <div>
                  <label
                    htmlFor="email"
                    className="mb-2 block text-sm font-medium text-[#000d2e]"
                  >
                    Email
                  </label>

                  <input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(e) => {
                      setEmail(e.target.value);
                      setEmailError("");
                      setServerError("");
                    }}
                    required
                    className={`${inputBase} ${
                      emailError ? inputInvalid : inputValid
                    }`}
                    placeholder="you@example.com"
                  />

                  {emailError && (
                    <p className="mt-1 text-sm text-red-500">{emailError}</p>
                  )}
                </div>

                {serverError && (
                  <p className="text-sm text-red-500">{serverError}</p>
                )}

                <motion.button
                  type="submit"
                  whileHover={{ scale: 1.01 }}
                  whileTap={{ scale: 0.99 }}
                  disabled={submitting}
                  className="w-full rounded-xl bg-[#000d2e] py-3.5 font-semibold text-white hover:bg-[#000618] disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {submitting ? "Sending..." : "Send Reset Link"}
                </motion.button>
              </form>
            )}

            {!message && (
              <p className="mt-6 text-center text-sm text-[#000d2e]/70">
                <button
                  type="button"
                  onClick={() => navigate("/login")}
                  className="font-medium text-[#000d2e] hover:underline"
                >
                  Back to Login
                </button>
              </p>
            )}
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}