/**
 * API Client for SSD System Backend
 * Handles all HTTP requests to backend endpoints
 */

// Get API base URL from environment or use default
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Types for API responses
export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface UserResponse {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

export interface ClaimSubmissionResponse {
  claim_id: string;
  claim_number: string;
  status: string;
  message: string;
  submitted_at: string;
}

export interface ClaimStatusResponse {
  claim_id: string;
  claim_number: string;
  deceased_national_id: string;
  claimant_name: string;
  status: string;
  submission_date: string;
  final_decision?: string;
  decision_reason?: string;
}

export interface ClaimListResponse {
  total: number;
  page: number;
  page_size: number;
  claims: ClaimStatusResponse[];
}

export interface ClaimRiskDetails {
  claim_id: string;
  risk_indicators: any[];
  risk_scores: any | null;
  processing_logs: any[];
}

export interface ClaimInvestigationResponse {
  claim_id: string;
  claim_number: string;
  previous_status: string;
  new_status: string;
  investigated_by: string;
  investigated_at: string;
  decision: string;
}

export interface ContributorRegistrationResponse {
  contributor_id: string;
  national_id: string;
  full_name: string;
  ss_record_id: string;
  message: string;
  registered_at: string;
}

export interface SpouseInfo {
  national_id: string;
  full_name: string;
  date_of_birth?: string;
  suffix?: string;
}

export interface ChildInfo {
  national_id: string;
  full_name: string;
  date_of_birth?: string;
}

export interface CitizenResponse {
  national_id: string;
  full_name: string;
  date_of_birth: string;
  gender?: string;
  place_of_birth?: string;
  address?: string;
  phone_number?: string;
  is_deceased: boolean;
  date_of_death?: string;
  cause_of_death?: string;
  marital_status?: string;
  spouse?: SpouseInfo;
  children?: ChildInfo[];
  created_at?: string;
  updated_at?: string;
}

export interface CitizenListResponse {
  total: number;
  page: number;
  page_size: number;
  citizens: CitizenResponse[];
}

export interface ApiError {
  status: number;
  message: string;
  detail?: string;
}

/**
 * Generic API request handler
 */
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  // Add authorization token if available
  const token = localStorage.getItem('access_token');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  // Handle authentication errors
  if (response.status === 401) {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    // Notify AuthContext so it clears state and ProtectedRoute can redirect
    window.dispatchEvent(new CustomEvent('auth:session-expired'));
    throw new Error('Session expired. Please login again.');
  }

  // Parse response
  let data;
  try {
    data = await response.json();
  } catch {
    if (!response.ok) {
      throw new Error(`HTTP Error: ${response.status}`);
    }
    data = null;
  }

  // Handle HTTP errors
  if (!response.ok) {
    const error: ApiError = {
      status: response.status,
      message: data?.detail || data?.message || 'An error occurred',
      detail: data?.detail,
    };
    throw error;
  }

  return data;
}

/**
 * Authentication API methods
 */
export const authAPI = {
  /**
   * Login with username and password
   */
  async login(username: string, password: string): Promise<AuthResponse> {
    const response = await apiRequest<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    
    // Store tokens
    localStorage.setItem('access_token', response.access_token);
    localStorage.setItem('refresh_token', response.refresh_token);
    
    return response;
  },

  /**
   * Register a new user
   */
  async register(username: string, email: string, password: string, fullName: string): Promise<UserResponse> {
    return apiRequest<UserResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        username,
        email,
        password,
        full_name: fullName,
      }),
    });
  },

  /**
   * Refresh access token
   */
  async refreshToken(): Promise<AuthResponse> {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = await apiRequest<AuthResponse>('/auth/refresh', {
      method: 'POST',
      body: JSON.stringify({ refresh_token: refreshToken }),
    });

    // Update stored token
    localStorage.setItem('access_token', response.access_token);
    
    return response;
  },

  /**
   * Get current user info
   */
  async getCurrentUser(): Promise<UserResponse> {
    return apiRequest<UserResponse>('/auth/me', {
      method: 'GET',
    });
  },

  /**
   * Logout
   */
  async logout(): Promise<void> {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },
};

/**
 * Claims API methods
 */
export const claimsAPI = {
  /**
   * Submit a new claim
   */
  async submitClaim(claimData: {
    deceased_national_id: string;
    claimant_national_id: string;
    claimant_name: string;
    claimant_relationship: string;
  }): Promise<ClaimSubmissionResponse> {
    return apiRequest<ClaimSubmissionResponse>('/claims/', {
      method: 'POST',
      body: JSON.stringify(claimData),
    });
  },

  /**
   * Get claim status and details
   */
  async getClaimStatus(claimId: string): Promise<ClaimStatusResponse> {
    return apiRequest<ClaimStatusResponse>(`/claims/${claimId}`, {
      method: 'GET',
    });
  },

  /**
   * Get all claims with optional filtering and pagination
   */
  async getUserClaims(
    page?: number,
    pageSize?: number,
    statusFilter?: string
  ): Promise<ClaimListResponse> {
    const params = new URLSearchParams();
    if (page !== undefined) params.append('page', page.toString());
    if (pageSize !== undefined) params.append('page_size', pageSize.toString());
    if (statusFilter) params.append('status_filter', statusFilter);

    return apiRequest<ClaimListResponse>(`/claims/?${params.toString()}`, {
      method: 'GET',
    });
  },

  /**
   * Get flagged claims for investigator review
   */
  async getClaimsForInvestigation(
    page?: number,
    pageSize?: number
  ): Promise<ClaimListResponse> {
    const params = new URLSearchParams();
    if (page !== undefined) params.append('page', page.toString());
    if (pageSize !== undefined) params.append('page_size', pageSize.toString());
    params.append('status_filter', 'flagged');

    return apiRequest<ClaimListResponse>(`/claims/?${params.toString()}`, {
      method: 'GET',
    });
  },

  /**
   * Get detailed risk assessment for a claim
   */
  async getClaimRiskDetails(claimId: string): Promise<ClaimRiskDetails> {
    return apiRequest<ClaimRiskDetails>(`/claims/${claimId}/risk-details`, {
      method: 'GET',
    });
  },

  /**
   * Submit investigation review
   */
  async submitInvestigationReview(claimId: string, reviewData: {
    notes: string;
    new_status: string;
    investigator_decision: string;
  }): Promise<ClaimInvestigationResponse> {
    return apiRequest<ClaimInvestigationResponse>(`/claims/${claimId}/investigate`, {
      method: 'PUT',
      body: JSON.stringify(reviewData),
    });
  },
};

/**
 * Admin API methods
 */
export const adminAPI = {
  /**
   * Get summary report (total claims, status distribution, avg risk scores)
   */
  async getSummaryReport(): Promise<any> {
    return apiRequest<any>('/admin/reports/summary', {
      method: 'GET',
    });
  },

  /**
   * Get fraud trends (indicator counts, severity distribution, top fraud indicators)
   */
  async getFraudTrends(): Promise<any> {
    return apiRequest<any>('/admin/reports/fraud-trends', {
      method: 'GET',
    });
  },

  /**
   * Get system health (DB, ML model, MongoDB statuses)
   */
  async getSystemHealth(): Promise<any> {
    return apiRequest<any>('/admin/system/health', {
      method: 'GET',
    });
  },

  /**
   * Get audit logs with pagination and optional filters
   */
  async getAuditLogs(page?: number, pageSize?: number, claimId?: string, stage?: string): Promise<any> {
    const params = new URLSearchParams();
    if (page !== undefined) params.append('page', page.toString());
    if (pageSize !== undefined) params.append('page_size', pageSize.toString());
    if (claimId) params.append('claim_id', claimId);
    if (stage) params.append('stage', stage);

    return apiRequest<any>(`/admin/audit-logs?${params.toString()}`, {
      method: 'GET',
    });
  },
};

/**
 * Contributors API methods (NSSA system)
 */
export const contributorsAPI = {
  /**
   * Register a new contributor by national ID
   */
  async registerContributor(national_id: string): Promise<ContributorRegistrationResponse> {
    return apiRequest<ContributorRegistrationResponse>('/contributors/register', {
      method: 'POST',
      body: JSON.stringify({ national_id }),
    });
  },
};

/**
 * Civil Registry API methods (separate portal)
 */
export const registryAPI = {
  /**
   * List citizens with pagination, search, and filter
   */
  async listCitizens(
    page?: number,
    pageSize?: number,
    search?: string,
    statusFilter?: string
  ): Promise<CitizenListResponse> {
    const params = new URLSearchParams();
    if (page !== undefined) params.append('page', page.toString());
    if (pageSize !== undefined) params.append('page_size', pageSize.toString());
    if (search) params.append('search', search);
    if (statusFilter) params.append('status_filter', statusFilter);

    return apiRequest<CitizenListResponse>(`/registry/citizens?${params.toString()}`, {
      method: 'GET',
    });
  },

  /**
   * Get a single citizen by national ID
   */
  async getCitizen(nationalId: string): Promise<CitizenResponse> {
    return apiRequest<CitizenResponse>(`/registry/citizens/${nationalId}`, {
      method: 'GET',
    });
  },

  /**
   * Add a new citizen to the registry
   */
  async createCitizen(data: {
    national_id: string;
    full_name: string;
    date_of_birth: string;
    gender?: string;
    place_of_birth?: string;
    address?: string;
    phone_number?: string;
    marital_status?: string;
    spouse?: SpouseInfo;
    children?: ChildInfo[];
  }): Promise<CitizenResponse> {
    return apiRequest<CitizenResponse>('/registry/citizens', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * Update a citizen record
   */
  async updateCitizen(nationalId: string, data: {
    full_name?: string;
    gender?: string;
    place_of_birth?: string;
    address?: string;
    phone_number?: string;
    is_deceased?: boolean;
    date_of_death?: string;
    cause_of_death?: string;
  }): Promise<CitizenResponse> {
    return apiRequest<CitizenResponse>(`/registry/citizens/${nationalId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  /**
   * Delete a citizen from the registry
   */
  async deleteCitizen(nationalId: string): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/registry/citizens/${nationalId}`, {
      method: 'DELETE',
    });
  },
};

export default {
  authAPI,
  claimsAPI,
  adminAPI,
  contributorsAPI,
  registryAPI,
};
