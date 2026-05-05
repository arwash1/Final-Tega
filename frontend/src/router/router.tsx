import {
  createBrowserRouter,
  Navigate,
  RouterProvider,
} from "react-router-dom";
import { Landing } from "../pages/Landing";
import { Login } from "../pages/Login";
import { Register } from "../pages/Register";
import { ForgotPassword } from "../pages/ForgotPassword";
import { ResetPassword } from "../pages/ResetPassword";
import { ResetSuccess } from "../pages/ResetSuccess";
import { Home } from "../pages/Home";
import { VerifyEmail } from "../pages/VerifyEmail";
import { getSessionMode } from "../lib/session";

function ProtectedHome() {
  const sessionMode = getSessionMode();

  if (!sessionMode) {
    return <Navigate to="/" replace />;
  }

  return <Home />;
}

function GuestOnlyAuth({ children }: { children: React.ReactNode }) {
  const sessionMode = getSessionMode();

  if (sessionMode === "user") {
    return <Navigate to="/home" replace />;
  }

  return <>{children}</>;
}

const router = createBrowserRouter([
  { path: "/", element: <Landing /> },
  {
    path: "/login",
    element: (
      <GuestOnlyAuth>
        <Login />
      </GuestOnlyAuth>
    ),
  },
  {
    path: "/register",
    element: (
      <GuestOnlyAuth>
        <Register />
      </GuestOnlyAuth>
    ),
  },
  {
    path: "/forgot-password",
    element: (
      <GuestOnlyAuth>
        <ForgotPassword />
      </GuestOnlyAuth>
    ),
  },
  { path: "/reset-password", element: <ResetPassword /> },
  { path: "/reset-success", element: <ResetSuccess /> },
  { path: "/verify-email", element: <VerifyEmail /> },
  { path: "/home", element: <ProtectedHome /> },
]);

export function AppRouter() {
  return <RouterProvider router={router} />;
}