import AuroraBackground from "../components/ui/AuroraBackground";
import Navbar from "../components/layout/Navbar";
import { ArrowRight, Sparkles } from "lucide-react";
import { motion } from "motion/react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { PUBLIC_MODE } from "../services/api";

export default function Landing() {
  const { user, loading } = useAuth();

  const requiresLogin = PUBLIC_MODE && !user;

  return (
    <main className="relative min-h-screen overflow-hidden">

      <AuroraBackground />

      <Navbar />

      {/* Landing page hero */}
      <section className="relative z-10 flex min-h-[85vh] flex-col items-center justify-center px-6 text-center">

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >

          <div className="mx-auto mb-8 flex w-fit items-center gap-2 rounded-full border border-violet-500/20 bg-violet-500/10 px-4 py-2 text-sm text-violet-300">
            <Sparkles size={15} />
            AI-Powered Code Intelligence
          </div>

          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl lg:text-7xl">
            Change with confidence.
            <br />
            <span className="gradient-text">
              Ship without surprises.
            </span>
          </h1>

          <p className="mx-auto mt-7 max-w-2xl text-lg leading-relaxed text-slate-400">
            Understand how every code change impacts your
            codebase. Visualize dependencies, assess risk,
            and discover which tests matter most.
          </p>

          <div className="mt-10 flex flex-wrap justify-center gap-4">

            
           {/* Open workspace or authentication page */}
<Link
  to={requiresLogin ? "/auth" : "/workspace"}
  className="flex items-center gap-3 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-7 py-4 font-semibold shadow-lg shadow-violet-500/20 transition hover:scale-105"
>
  {loading && PUBLIC_MODE
    ? "Loading..."
    : requiresLogin
      ? "Get Started"
      : "Open Workspace"}

  <ArrowRight size={19} />
</Link>

            {/* Open workspace with sample data */}
            <Link
              to="/workspace?demo=1"
              className="rounded-xl border border-white/15 bg-white/5 px-7 py-4 font-semibold transition hover:bg-white/10"
            >
              Explore CodeTrace
            </Link>

          </div>

        </motion.div>

      </section>

    </main>
  );
}