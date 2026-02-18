import { useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { loginUser, register } from "../services/api";

export function useAuth() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const isAuthenticated = !!localStorage.getItem("token");

  const login = useCallback(
    async (email: string, password: string) => {
      setError("");
      setLoading(true);
      try {
        const res = await loginUser(email, password);
        localStorage.setItem("token", res.data.access_token);
        navigate("/analyze");
      } catch (err: any) {
        setError(err.response?.data?.detail || "Login failed");
      } finally {
        setLoading(false);
      }
    },
    [navigate]
  );

  const signup = useCallback(
    async (email: string, password: string, fullName: string) => {
      setError("");
      setLoading(true);
      try {
        const res = await register(email, password, fullName);
        localStorage.setItem("token", res.data.access_token);
        navigate("/analyze");
      } catch (err: any) {
        setError(err.response?.data?.detail || "Registration failed");
      } finally {
        setLoading(false);
      }
    },
    [navigate]
  );

  const logout = useCallback(() => {
    localStorage.removeItem("token");
    navigate("/login");
  }, [navigate]);

  return { login, signup, logout, loading, error, isAuthenticated, setError };
}
