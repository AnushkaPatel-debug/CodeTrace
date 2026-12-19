import { useState, useEffect } from "react";
import { Sun, Moon } from "lucide-react";

export default function ThemeToggle() {
  // Restore the previously selected theme
  const [theme, setTheme] = useState(
    () => localStorage.getItem("codetrace_theme") || "dark"
  );

  // Apply and save the theme
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("codetrace_theme", theme);
  }, [theme]);

  // Switch between light and dark
  function toggleTheme() {
    setTheme((previous) =>
      previous === "dark" ? "light" : "dark"
    );
  }

  return (
    <button
      type="button"
      onClick={toggleTheme}
      title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
      aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
      className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/10 transition hover:bg-violet-500/10"
    >
      {theme === "dark" ? (
        <Sun size={19} className="text-amber-400" />
      ) : (
        <Moon size={19} className="text-violet-600" />
      )}
    </button>
  );
}