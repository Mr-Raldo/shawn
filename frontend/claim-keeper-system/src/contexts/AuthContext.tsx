import { createContext, useContext, useState, useEffect, ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import {
  getAccessToken,
  clearAuth,
  decodeToken,
  isTokenExpired,
  getUserRoleFromToken,
} from "@/lib/auth";
import { authAPI, UserResponse } from "@/lib/api";

interface AuthUser {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: string;
}

interface AuthContextType {
  user: AuthUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (user?: AuthUser) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  login: () => {},
  logout: () => {},
});

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Listen for 401 responses from any API call and clear session
  useEffect(() => {
    const handleSessionExpired = () => {
      clearAuth();
      setUser(null);
    };
    window.addEventListener('auth:session-expired', handleSessionExpired);
    return () => window.removeEventListener('auth:session-expired', handleSessionExpired);
  }, []);

  // Check for existing session on mount
  useEffect(() => {
    const initAuth = async () => {
      const token = getAccessToken();

      if (!token || isTokenExpired(token)) {
        clearAuth();
        setUser(null);
        setIsLoading(false);
        return;
      }

      // Token exists and isn't expired — try to get user info
      try {
        const userData = await authAPI.getCurrentUser();
        setUser({
          id: userData.id,
          username: userData.username,
          email: userData.email,
          full_name: userData.full_name,
          role: userData.role,
        });
      } catch {
        // If the token was cleared (e.g. 401), don't restore from decoded payload
        if (!getAccessToken()) {
          setUser(null);
          return;
        }
        // Network/other error — extract basic info from token as fallback
        const decoded = decodeToken(token);
        if (decoded) {
          setUser({
            id: decoded.user_id || "",
            username: decoded.username || "",
            email: "",
            full_name: "",
            role: decoded.role || "",
          });
        } else {
          clearAuth();
          setUser(null);
        }
      } finally {
        setIsLoading(false);
      }
    };

    initAuth();
  }, []);

  const login = (userData?: AuthUser) => {
    if (userData) {
      setUser(userData);
    } else {
      // Extract from stored token
      const token = getAccessToken();
      if (token) {
        const decoded = decodeToken(token);
        if (decoded) {
          setUser({
            id: decoded.user_id || "",
            username: decoded.username || "",
            email: "",
            full_name: "",
            role: decoded.role || "",
          });
        }
      }
    }
  };

  const logout = () => {
    clearAuth();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

export default AuthContext;
