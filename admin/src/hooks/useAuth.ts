import { useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { login as loginApi } from "../services/api";

export function useAdminAuth() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const isAuthenticated = !!localStorage.getItem("admin_token");

  const login = useCallback(
    async (email: string, password: string) => {
      setError("");
      setLoading(true);
      try {
        const res = await loginApi(email, password);
        localStorage.setItem("admin_token", res.data.access_token);
        navigate("/");
      } catch (err: any) {
        setError(err.response?.data?.detail || "Authentication failed");
      } finally {
        setLoading(false);
      }
    },
    [navigate]
  );

  const logout = useCallback(() => {
    localStorage.removeItem("admin_token");
    navigate("/login");
  }, [navigate]);

  return { login, logout, loading, error, isAuthenticated, setError };
}
