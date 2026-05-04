import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';

import tegaLogo from '../assets/Tega_main.svg';

/** Sidebar blue logo: served from public folder for reliable loading */
const TEGA_LOGO_BLUE_URL = '/Tega_blue.svg';

interface LogoProps {
  size?: 'xs' | 'sm' | 'md' | 'lg';
  linkTo?: string;
  variant?: 'light' | 'dark';
  /** 'main' = colored logo (landing), 'blue' = blue/dark logo (sidebar) */
  source?: 'main' | 'blue';
  className?: string;
}

const sizeClasses = {
  xs: 'h-16 w-auto',
  sm: 'h-36 w-auto',
  md: 'h-48 w-auto',
  lg: 'h-72 md:h-80 w-auto',
};

export function Logo({ size = 'md', linkTo, variant = 'light', source = 'main', className = '' }: LogoProps) {
  const logoSrc = source === 'blue' ? TEGA_LOGO_BLUE_URL : tegaLogo;
  const img = (
    <motion.img
      src={logoSrc}
      alt="Tega"
      className={`mx-auto block ${sizeClasses[size]} ${className}`}
      whileHover={{ scale: linkTo ? 1.02 : 1 }}
      transition={{ duration: 0.2 }}
    />
  );

  if (linkTo) {
    return (
      <Link
        to={linkTo}
        className={`block w-full flex justify-center focus:outline-none focus:ring-2 focus:ring-offset-2 rounded-lg ${variant === 'light' ? 'focus:ring-white/30' : 'focus:ring-[#000d2e]/30'}`}
      >
        {img}
      </Link>
    );
  }

  return img;
}
