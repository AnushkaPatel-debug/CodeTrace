import {
    createContext,
    useContext,
    useEffect,
    useState,
  } from "react";
  
  import { supabase } from "../lib/supabase";
  
  const AuthContext = createContext(null);
  
  export function AuthProvider({ children }) {
    const [session, setSession] = useState(null);
    const [loading, setLoading] = useState(true);
  
    useEffect(() => {
        if (!supabase) {
            setLoading(false);
            return;
          }
      let active = true;
  
      // Listen for login, logout and token refresh
      const { data: { subscription } } =
        supabase.auth.onAuthStateChange((event, session) => {
          if (!active) return;
  
          setSession(session);
          setLoading(false);
        });
  
      // Remove listener when component unmounts
      return () => {
        active = false;
        subscription.unsubscribe();
      };
    }, []);
  
    // Terminate the authentication session
    async function logout() {
      const { error } = await supabase.auth.signOut();
  
      if (error) throw error;
    }
  
    return (
      <AuthContext.Provider
        value={{
          session,
          user: session?.user ?? null,
          loading,
          logout,
        }}
      >
        {children}
      </AuthContext.Provider>
    );
  }
  
  // Access authentication from any component
  export function useAuth() {
    return useContext(AuthContext);
  }