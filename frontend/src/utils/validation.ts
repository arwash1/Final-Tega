export const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
export const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=(?:.*\d){6,}).+$/;

export const EMAIL_ERROR = 'Please enter a valid email address.';
export const PASSWORD_ERROR =
  'Password must contain at least 1 uppercase letter, 1 lowercase letter and 6 numbers.';
export const CONFIRM_PASSWORD_ERROR = 'Passwords do not match.';

export function isValidEmail(value: string): boolean {
  return emailRegex.test(value.trim());
}

export function isValidPassword(value: string): boolean {
  return passwordRegex.test(value);
}
