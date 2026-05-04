import { useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Logo } from "../components/Logo";
import { Starfield } from "../components/Starfield";
import {
  isValidEmail,
  isValidPassword,
  EMAIL_ERROR,
  PASSWORD_ERROR,
  CONFIRM_PASSWORD_ERROR,
} from "../utils/validation";
import { registerUser } from "../lib/auth";

export function Register() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [emailError, setEmailError] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [confirmPasswordError, setConfirmPasswordError] = useState("");
  const [serverError, setServerError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setEmailError("");
    setPasswordError("");
    setConfirmPasswordError("");
    setServerError("");
    setSuccessMessage("");

    const emailValid = isValidEmail(email);
    const passwordValid = isValidPassword(password);
    const confirmValid = password === confirmPassword;

    if (!emailValid) {
      setEmailError(EMAIL_ERROR);
    }

    if (!passwordValid) {
      setPasswordError(PASSWORD_ERROR);
    }

    if (!confirmValid) {
      setConfirmPasswordError(CONFIRM_PASSWORD_ERROR);
    }

    if (!emailValid || !passwordValid || !confirmValid) {
      return;
    }

    try {
      setSubmitting(true);

      const data = await registerUser({
        name: name.trim(),
        email,
        password,
      });

      setSuccessMessage(
        data.message ||
          "Account created successfully. Please check your email and verify your account before logging in.",
      );

      setName("");
      setEmail("");
      setPassword("");
      setConfirmPassword("");
    } catch (err) {
      setServerError(err instanceof Error ? err.message : "Register failed");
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
            <h1 className="mb-6 text-center text-2xl font-bold text-[#000d2e]">
              Create your account
            </h1>

            {successMessage ? (
              <div className="text-center">
                <p className="mb-6 text-sm text-[#000d2e]/85">{successMessage}</p>
                <Link
                  to="/login"
                  className="inline-block w-full rounded-xl bg-[#000d2e] py-3.5 font-semibold text-white hover:bg-[#000618]"
                >
                  Go to Login
                </Link>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-5">
                <div>
                  <label
                    htmlFor="name"
                    className="mb-2 block text-sm font-medium text-[#000d2e]"
                  >
                    Name
                  </label>
                  <input
                    id="name"
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                    className={`${inputBase} ${inputValid}`}
                    placeholder="Name"
                  />
                </div>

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
                    placeholder="Email"
                  />
                  {emailError && (
                    <p className="mt-1 text-sm text-red-500">{emailError}</p>
                  )}
                </div>

                <div>
                  <label
                    htmlFor="password"
                    className="mb-2 block text-sm font-medium text-[#000d2e]"
                  >
                    Password
                  </label>

                  <div className="relative">
                    <input
                      id="password"
                      type={showPassword ? "text" : "password"}
                      value={password}
                      onChange={(e) => {
                        setPassword(e.target.value);
                        setPasswordError("");
                        setServerError("");
                        if (confirmPassword) {
                          setConfirmPasswordError("");
                        }
                      }}
                      required
                      className={`${inputBase} ${
                        passwordError ? inputInvalid : inputValid
                      } pr-12`}
                      placeholder="Password"
                    />

                    <button
                      type="button"
                      onClick={() => setShowPassword((prev) => !prev)}
                      className="absolute inset-y-0 right-3 flex items-center text-[#000d2e]/50 hover:text-[#000d2e]"
                      aria-label={showPassword ? "Hide password" : "Show password"}
                      title={showPassword ? "Hide password" : "Show password"}
                    >
                      {showPassword ? (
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
                            d="M3 3l18 18"
                          />
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M10.584 10.587a2 2 0 002.828 2.829"
                          />
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M9.88 5.09A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.542 7a9.97 9.97 0 01-4.132 5.105M6.228 6.228A9.965 9.965 0 002.458 12c1.274 4.057 5.065 7 9.542 7a9.96 9.96 0 005.772-1.772"
                          />
                        </svg>
                      ) : (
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
                            d="M15 12a3 3 0 11-6 0 3 3 0 016 0Z"
                          />
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7Z"
                          />
                        </svg>
                      )}
                    </button>
                  </div>

                  {passwordError && (
                    <p className="mt-1 text-sm text-red-500">{passwordError}</p>
                  )}
                </div>

                <div>
                  <label
                    htmlFor="confirmPassword"
                    className="mb-2 block text-sm font-medium text-[#000d2e]"
                  >
                    Confirm Password
                  </label>

                  <div className="relative">
                    <input
                      id="confirmPassword"
                      type={showConfirmPassword ? "text" : "password"}
                      value={confirmPassword}
                      onChange={(e) => {
                        setConfirmPassword(e.target.value);
                        setConfirmPasswordError("");
                        setServerError("");
                      }}
                      required
                      className={`${inputBase} ${
                        confirmPasswordError ? inputInvalid : inputValid
                      } pr-12`}
                      placeholder="Confirm Password"
                    />

                    <button
                      type="button"
                      onClick={() => setShowConfirmPassword((prev) => !prev)}
                      className="absolute inset-y-0 right-3 flex items-center text-[#000d2e]/50 hover:text-[#000d2e]"
                      aria-label={
                        showConfirmPassword ? "Hide password" : "Show password"
                      }
                      title={
                        showConfirmPassword ? "Hide password" : "Show password"
                      }
                    >
                      {showConfirmPassword ? (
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
                            d="M3 3l18 18"
                          />
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M10.584 10.587a2 2 0 002.828 2.829"
                          />
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M9.88 5.09A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.542 7a9.97 9.97 0 01-4.132 5.105M6.228 6.228A9.965 9.965 0 002.458 12c1.274 4.057 5.065 7 9.542 7a9.96 9.96 0 005.772-1.772"
                          />
                        </svg>
                      ) : (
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
                            d="M15 12a3 3 0 11-6 0 3 3 0 016 0Z"
                          />
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7Z"
                          />
                        </svg>
                      )}
                    </button>
                  </div>

                  {confirmPasswordError && (
                    <p className="mt-1 text-sm text-red-500">
                      {confirmPasswordError}
                    </p>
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
                  {submitting ? "Creating account..." : "Sign up"}
                </motion.button>
              </form>
            )}

            <p className="mt-6 text-center text-sm text-[#000d2e]/70">
              Already have an account?{" "}
              <Link
                to="/login"
                className="font-medium text-[#000d2e] hover:underline"
              >
                Log in
              </Link>
            </p>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}