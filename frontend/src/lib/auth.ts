const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8001";

type ApiErrorResponse = {
  detail?: string;
  message?: string;
};

export type LoginPayload = {
  email: string;
  password: string;
};

export type RegisterPayload = {
  name: string;
  email: string;
  password: string;
};

export type LoginResponse = {
  user_id: number;
  name: string;
  email: string;
};

export type RegisterResponse = {
  ok?: boolean;
  user_id?: number;
  email_sent?: boolean;
  message?: string;
};

export type ForgotPasswordResponse = {
  message: string;
  email_sent?: boolean;
};

export type ResetPasswordPayload = {
  token: string;
  newPassword: string;
  confirmPassword: string;
};

export type ResetPasswordResponse = {
  message: string;
};

export type VerifyEmailResponse = {
  ok?: boolean;
  message: string;
};

async function parseResponse<T>(response: Response): Promise<T> {
  const contentType = response.headers.get("content-type") || "";
  const isJson = contentType.includes("application/json");
  const data = isJson ? await response.json() : null;

  if (!response.ok) {
    const errorData = data as ApiErrorResponse | null;

    let errorMessage = "Something went wrong. Please try again.";

    if (typeof errorData?.detail === "string") {
      errorMessage = errorData.detail;
    } else if (typeof errorData?.message === "string") {
      errorMessage = errorData.message;
    }

    throw new Error(errorMessage);
  }

  return data as T;
}

export async function registerUser(
  payload: RegisterPayload,
): Promise<RegisterResponse> {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  return parseResponse<RegisterResponse>(response);
}

export async function loginUser(
  payload: LoginPayload,
): Promise<LoginResponse> {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  return parseResponse<LoginResponse>(response);
}

export async function forgotPassword(
  email: string,
): Promise<ForgotPasswordResponse> {
  const response = await fetch(`${API_BASE_URL}/auth/forgot-password`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email }),
  });

  return parseResponse<ForgotPasswordResponse>(response);
}

export async function resetPassword(
  payload: ResetPasswordPayload,
): Promise<ResetPasswordResponse> {
  const response = await fetch(`${API_BASE_URL}/auth/reset-password`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      token: payload.token,
      new_password: payload.newPassword,
      confirm_password: payload.confirmPassword,
    }),
  });

  return parseResponse<ResetPasswordResponse>(response);
}

export async function verifyEmail(token: string): Promise<VerifyEmailResponse> {
  const response = await fetch(`${API_BASE_URL}/auth/verify-email`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ token }),
  });

  return parseResponse<VerifyEmailResponse>(response);
}

export type GuestSessionResponse = {
  ok: boolean;
  guest_token: string;
  usage_count: number;
  limit: number;
};

export type GuestMessageResponse = {
  ok: boolean;
  limit_reached?: boolean;
  guest_token?: string;
  usage_count: number;
  limit: number;
  assistant_response?: string;
};

export async function startGuestSession(): Promise<GuestSessionResponse> {
  const response = await fetch(`${API_BASE_URL}/guest/start`, {
    method: "POST",
  });

  return parseResponse<GuestSessionResponse>(response);
}

export async function sendGuestMessage(
  guestToken: string | null,
  content: string,
  file?: File | null,
): Promise<GuestMessageResponse> {
  const formData = new FormData();

  if (guestToken) {
    formData.append("guest_token", guestToken);
  }

  if (content && content.trim()) {
    formData.append("content", content);
  }

  if (file) {
    formData.append("file", file);
  }

  const response = await fetch(`${API_BASE_URL}/guest/message`, {
    method: "POST",
    body: formData,
  });

  return parseResponse<GuestMessageResponse>(response);
}

export type ConversationItemResponse = {
  conversation_id: number;
  title: string;
  created_at: string;
};

export type MessageItemResponse = {
  message_id: number;
  role: "user" | "assistant";
  content: string;
  created_at: string;
};

export async function createConversation(userId: number, title?: string) {
  const response = await fetch(`${API_BASE_URL}/chat/conversations`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      user_id: userId,
      title,
    }),
  });

  return parseResponse<{
    ok: boolean;
    conversation_id: number;
    title: string;
    created_at: string;
  }>(response);
}

export async function listConversations(userId: number) {
  const response = await fetch(
    `${API_BASE_URL}/chat/conversations?user_id=${userId}`,
  );

  return parseResponse<{
    ok: boolean;
    items: ConversationItemResponse[];
  }>(response);
}

export async function getConversationMessages(conversationId: number) {
  const response = await fetch(
    `${API_BASE_URL}/chat/conversations/${conversationId}/messages`,
  );

  return parseResponse<{
    ok: boolean;
    conversation_id: number;
    items: MessageItemResponse[];
  }>(response);
}

export async function addConversationMessage(
  conversationId: number,
  role: "user" | "assistant",
  content: string,
  file?: File | null,
) {
  const formData = new FormData();
  formData.append("role", role);

  if (content && content.trim()) {
    formData.append("content", content);
  }

  if (file) {
    formData.append("file", file);
  }

  const response = await fetch(
    `${API_BASE_URL}/chat/conversations/${conversationId}/messages`,
    {
      method: "POST",
      body: formData,
    },
  );

  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.detail || "Something went wrong");
  }

  const contentType = response.headers.get("content-type") || "";

  if (contentType.includes("text/csv")) {
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    const disposition = response.headers.get("content-disposition") || "";
    const filename = disposition.split("filename=")[1] || "translated.csv";

    a.href = url;
    a.download = filename;
    a.click();

    URL.revokeObjectURL(url);

    return {
      ok: true,
      conversation_id: conversationId,
      message_id: 0,
      created_at: new Date().toISOString(),
      assistant_response: "CSV translated and downloaded successfully!",
      is_csv: true,
    };
  }

  return parseResponse<{
    ok: boolean;
    conversation_id: number;
    message_id: number;
    created_at: string;
    assistant_response: string;
  }>(response);
}

export async function deleteConversation(conversationId: number) {
  const response = await fetch(
    `${API_BASE_URL}/chat/conversations/${conversationId}`,
    {
      method: "DELETE",
    },
  );

  return parseResponse<{
    ok: boolean;
    deleted_conversation_id: number;
  }>(response);
}