import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Code2, Mail, Lock, User, ArrowRight } from "lucide-react";
import { supabase } from "../lib/supabase";

export default function Auth() {
  const navigate = useNavigate();

  const [isLogin, setIsLogin] = useState(true);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [hasError, setHasError] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!supabase) {
        alert("Authentication is not configured.");
        return;
      }

    if (loading) return;

    setLoading(true);
    setMessage("");
    setHasError(false);

    try {
      if (isLogin) {
        // Authenticate existing user
        const { error } = await supabase.auth.signInWithPassword({
          email,
          password,
        });

        if (error) throw error;

        navigate("/workspace", { replace: true });

      } else {
        // Register new user
        const { data, error } = await supabase.auth.signUp({
          email,
          password,
          options: {
            data: { full_name: name },
            emailRedirectTo: `${window.location.origin}/workspace`,
          },
        });

        if (error) throw error;

        if (data.session) {
          navigate("/workspace", { replace: true });
        } else {
          setMessage(
            "Check your email to confirm your account."
          );
        }
      }
    } catch (error) {
      setHasError(true);
      setMessage(error.message || "Authentication failed.");
    } finally {
      setLoading(false);
    }
  }

  const inputStyle =
    "w-full rounded-xl border border-white/10 bg-[#080b14] py-3 pl-11 pr-4 text-sm text-white outline-none focus:border-violet-500";

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#080b14] px-5 py-10 text-white">

      <div className="w-full max-w-md">

        <Link
          to="/"
          className="mb-8 flex items-center justify-center gap-3"
        >
          <div className="rounded-xl bg-violet-600 p-3">
            <Code2 size={26} />
          </div>

          <span className="text-2xl font-bold">
            CodeTrace
          </span>
        </Link>

        <div className="rounded-2xl border border-white/10 bg-[#101421] p-8 shadow-2xl">

          <h1 className="text-2xl font-bold">
            {isLogin ? "Welcome back" : "Create your account"}
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Your intelligent code analysis workspace.
          </p>

          <form
            onSubmit={handleSubmit}
            className="mt-8 space-y-5"
          >

            {!isLogin && (
              <div className="relative">
                <User
                  size={18}
                  className="absolute left-4 top-3.5 text-slate-400"
                />

                <input
                  type="text"
                  placeholder="Full name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className={inputStyle}
                  required
                />
              </div>
            )}

            <div className="relative">
              <Mail
                size={18}
                className="absolute left-4 top-3.5 text-slate-400"
              />

              <input
                type="email"
                placeholder="Email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className={inputStyle}
                required
              />
            </div>

            <div className="relative">
              <Lock
                size={18}
                className="absolute left-4 top-3.5 text-slate-400"
              />

              <input
                type="password"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className={inputStyle}
                minLength={isLogin ? undefined : 8}
                required
              />
            </div>

            {message && (
              <div
                role={hasError ? "alert" : "status"}
                className={`rounded-xl p-3 text-sm ${
                  hasError
                    ? "bg-red-500/10 text-red-400"
                    : "bg-emerald-500/10 text-emerald-400"
                }`}
              >
                {message}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 py-3 font-semibold transition hover:bg-violet-500 disabled:opacity-50"
            >
              {loading
                ? "Please wait..."
                : isLogin
                  ? "Sign In"
                  : "Create Account"}

              {!loading && <ArrowRight size={18} />}
            </button>

          </form>

          <div className="mt-6 text-center text-sm text-slate-400">

            {isLogin
              ? "Don't have an account? "
              : "Already have an account? "}

            <button
              type="button"
              disabled={loading}
              onClick={() => {
                setIsLogin(!isLogin);
                setMessage("");
                setHasError(false);
              }}
              className="font-semibold text-violet-400"
            >
              {isLogin ? "Sign Up" : "Sign In"}
            </button>

          </div>

          <div className="my-6 border-t border-white/10" />

          <Link
            to="/workspace?demo=1"
            className="block rounded-xl border border-white/10 py-3 text-center text-sm text-slate-300 hover:bg-white/5"
          >
            Continue as Guest
          </Link>

        </div>

        <p className="mt-6 text-center text-xs text-slate-500">
          AI-Powered Software Architecture Intelligence
        </p>

      </div>

    </div>
  );
}