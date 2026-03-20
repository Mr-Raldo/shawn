/**
 * Authentication utilities and hooks
 * Helper functions for auth operations throughout the app
 */

/**
 * Get the current access token from localStorage
 */
export function getAccessToken(): string | null {
  return localStorage.getItem('access_token');
}

/**
 * Get the current refresh token from localStorage
 */
export function getRefreshToken(): string | null {
  return localStorage.getItem('refresh_token');
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(): boolean {
  return !!getAccessToken();
}

/**
 * Clear all authentication data
 */
export function clearAuth(): void {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
}

/**
 * Set authentication tokens
 */
export function setAuthTokens(accessToken: string, refreshToken: string): void {
  localStorage.setItem('access_token', accessToken);
  localStorage.setItem('refresh_token', refreshToken);
}

/**
 * Decode JWT token (basic decoding, verify on backend)
 */
export function decodeToken(token: string): any {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    return JSON.parse(jsonPayload);
  } catch (err) {
    console.error('Failed to decode token:', err);
    return null;
  }
}

/**
 * Check if token is expired
 */
export function isTokenExpired(token: string): boolean {
  const decoded = decodeToken(token);
  if (!decoded || !decoded.exp) return true;
  
  // Check if expiration is in the past (add 60 second buffer)
  return decoded.exp * 1000 < Date.now() + 60000;
}

/**
 * Get user ID from token
 */
export function getUserIdFromToken(): string | null {
  const token = getAccessToken();
  if (!token) return null;
  
  const decoded = decodeToken(token);
  return decoded?.sub || decoded?.user_id || null;
}

/**
 * Get user role from token
 */
export function getUserRoleFromToken(): string | null {
  const token = getAccessToken();
  if (!token) return null;
  
  const decoded = decodeToken(token);
  return decoded?.role || null;
}

export default {
  getAccessToken,
  getRefreshToken,
  isAuthenticated,
  clearAuth,
  setAuthTokens,
  decodeToken,
  isTokenExpired,
  getUserIdFromToken,
  getUserRoleFromToken,
};
