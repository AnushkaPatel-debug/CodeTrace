import { lazy, Suspense } from "react";
import { AuthProvider } from "./context/AuthContext";
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Landing from "./pages/Landing";
import Auth from "./pages/Auth";

// Lazy-load workspace
const Workspace = lazy(() => import("./pages/Workspace"));

// Loading screen
function PageLoader() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center">

      <div className="h-12 w-12 animate-spin rounded-full border-2 border-violet-500/20 border-t-violet-500" />

      <h2 className="mt-6 text-xl font-semibold">
        Loading CodeTrace
      </h2>

      <p className="mt-2 text-sm text-slate-400">
        Preparing your intelligence workspace...
      </p>

    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
    <AuthProvider>

      <Suspense fallback={<PageLoader />}>

        <Routes>

          {/* Landing page */}
          <Route path="/" element={<Landing />} />

          {/* Login and signup */}
          <Route path="/auth" element={<Auth />} />

          {/* Intelligence workspace */}
          <Route path="/workspace" element={<Workspace />} />

          {/* Redirect unknown URLs */}
          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />

        </Routes>

      </Suspense>
      </AuthProvider>

    </BrowserRouter>
    
  );
}