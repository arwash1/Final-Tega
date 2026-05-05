function parseDateInput(dateInput: string | Date): Date {
  if (dateInput instanceof Date) {
    return dateInput;
  }

  const hasTimezone = /[zZ]$|[+\-]\d{2}:\d{2}$/.test(dateInput);
  const normalized = hasTimezone ? dateInput : `${dateInput}Z`;

  return new Date(normalized);
}

export function formatHistoryTime(dateInput: string | Date): string {
  const date = parseDateInput(dateInput);

  if (Number.isNaN(date.getTime())) {
    return "Recently";
  }

  const now = new Date();
  const diffMs = now.getTime() - date.getTime();

  const minute = 60 * 1000;
  const hour = 60 * minute;
  const day = 24 * hour;

  if (diffMs < minute) {
    return "Just now";
  }

  if (diffMs < hour) {
    const minutes = Math.floor(diffMs / minute);
    return `${minutes} min ago`;
  }

  if (diffMs < day) {
    const hours = Math.floor(diffMs / hour);
    return `${hours} hour${hours > 1 ? "s" : ""} ago`;
  }

  if (diffMs < 7 * day) {
    const days = Math.floor(diffMs / day);
    return `${days} day${days > 1 ? "s" : ""} ago`;
  }

  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}