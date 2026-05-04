import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Logo } from '../components/Logo';

export function ResetSuccess() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="min-h-screen flex bg-gradient-to-b from-[#000d2e] to-[#000618]"
    >
      <div className="hidden md:flex flex-1 items-center justify-center p-12">
        <motion.div
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <Logo size="lg" variant="light" />
        </motion.div>
      </div>
      <div className="flex-1 flex items-center justify-center p-6 md:p-12">
        <motion.div
          initial={{ x: 20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="w-full max-w-md"
        >
          <div className="md:hidden mb-8 flex justify-center">
            <Logo size="md" variant="light" linkTo="/" />
          </div>
          <div className="rounded-2xl bg-[#F2F4F8] p-8 shadow-xl text-center">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.2, type: 'spring', stiffness: 200 }}
              className="inline-flex items-center justify-center w-16 h-16 rounded-full border-2 border-[#000d2e] text-[#000d2e] mb-6"
            >
              <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </motion.div>
            <h1 className="text-2xl font-bold text-[#000d2e] mb-2">Success</h1>
            <p className="text-[#000d2e]/80 mb-8">Password reset successfully</p>
            <Link to="/login">
              <motion.span
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className="inline-block w-full py-3.5 rounded-xl bg-[#000d2e] text-white font-semibold hover:bg-[#000618] transition-colors"
              >
                Back to Login
              </motion.span>
            </Link>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}
