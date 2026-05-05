export const SESSION_KEYS = {
  mode: "tega_mode",
  user: "tega_user",
  userId: "tega_user_id",
  guestCount: "tega_guest_messages",
  guestToken: "tega_guest_token",
} as const;

export type SessionMode = "guest" | "user";

export type StoredUser = {
  user_id: number;
  name: string;
  email: string;
};

export function getSessionMode(): SessionMode | null {
  const mode = localStorage.getItem(SESSION_KEYS.mode);

  if (mode === "guest" || mode === "user") {
    return mode;
  }

  return null;
}

export function setSessionMode(mode: SessionMode) {
  localStorage.setItem(SESSION_KEYS.mode, mode);
}

export function clearSessionMode() {
  localStorage.removeItem(SESSION_KEYS.mode);
}

export function getStoredUser(): StoredUser | null {
  const rawUser = localStorage.getItem(SESSION_KEYS.user);

  if (!rawUser) {
    return null;
  }

  try {
    const parsedUser = JSON.parse(rawUser) as StoredUser;

    if (
      typeof parsedUser.user_id === "number" &&
      typeof parsedUser.name === "string" &&
      typeof parsedUser.email === "string"
    ) {
      return parsedUser;
    }

    return null;
  } catch {
    return null;
  }
}

export function setStoredUser(user: StoredUser) {
  localStorage.setItem(SESSION_KEYS.user, JSON.stringify(user));
  localStorage.setItem(SESSION_KEYS.userId, String(user.user_id));
}

export function clearStoredUser() {
  localStorage.removeItem(SESSION_KEYS.user);
  localStorage.removeItem(SESSION_KEYS.userId);
}

export function getStoredUserId(): number | null {
  const rawUserId = localStorage.getItem(SESSION_KEYS.userId);

  if (!rawUserId) {
    return null;
  }

  const userId = Number(rawUserId);

  return Number.isNaN(userId) ? null : userId;
}

export function isGuestMode() {
  return getSessionMode() === "guest";
}

export function isUserMode() {
  return getSessionMode() === "user";
}

export function getGuestMessageCount() {
  const rawCount = localStorage.getItem(SESSION_KEYS.guestCount);

  if (!rawCount) {
    return 0;
  }

  const count = Number(rawCount);

  return Number.isNaN(count) ? 0 : count;
}

export function setGuestMessageCount(count: number) {
  localStorage.setItem(SESSION_KEYS.guestCount, String(count));
}

export function increaseGuestMessageCount() {
  const nextCount = getGuestMessageCount() + 1;
  setGuestMessageCount(nextCount);
  return nextCount;
}

export function clearGuestMessageCount() {
  localStorage.removeItem(SESSION_KEYS.guestCount);
}

export function getGuestToken() {
  return localStorage.getItem(SESSION_KEYS.guestToken);
}

export function setGuestToken(token: string) {
  localStorage.setItem(SESSION_KEYS.guestToken, token);
}

export function clearGuestToken() {
  localStorage.removeItem(SESSION_KEYS.guestToken);
}

export function clearAllSessionData() {
  clearSessionMode();
  clearStoredUser();
  clearGuestMessageCount();
  clearGuestToken();
}