import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, setUnauthorizedHandler, tokenStore } from "../api/client";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);
const USER_KEY = "stubly.user";

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return tokenStore.get() ? JSON.parse(localStorage.getItem(USER_KEY)) : null; } catch { return null; }
  });

  const logout = useCallback(() => {
    tokenStore.clear();
    localStorage.removeItem(USER_KEY);
    setUser(null);
  }, []);

  // An expired/invalid token anywhere in the app logs the user out.
  useEffect(() => setUnauthorizedHandler(logout), [logout]);

  const login = async (email, password) => {
    const res = await api.login({ email, password });
    tokenStore.set(res.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    setUser(res.user);
  };

  const register = async (name, email, password) => {
    await api.register({ name, email, password });
    await login(email, password);
  };

  return (
    <AuthContext.Provider value={{ user, isAdmin: user?.role === "admin", login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
