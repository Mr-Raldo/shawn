# Frontend-Backend Integration Guide

This document outlines how the frontend is connected to the backend API endpoints.

## Environment Setup

### Configuration Files

- `.env.local` - Local development environment variables
- `.env.example` - Example environment template

### Required Environment Variables

```env
# API Configuration
VITE_API_URL=http://localhost:8000/api/v1

# Environment
VITE_ENV=development
```

Update the `VITE_API_URL` to match your backend server URL.

## API Client (`src/lib/api.ts`)

The centralized API client handles all communication with the backend.

### Features

- Automatic token management (JWT)
- Authorization headers with Bearer tokens
- Global error handling and redirect on 401
- Centralized request/response handling
- Type-safe API calls

### Token Storage

Tokens are stored in browser's `localStorage`:
- `access_token` - JWT access token
- `refresh_token` - JWT refresh token

### Usage

```typescript
import { authAPI, claimsAPI, adminAPI } from '@/lib/api';

// Login
await authAPI.login(username, password);

// Submit a claim
await claimsAPI.submitClaim({
  deceased_national_id: "ID-123",
  deceased_full_name: "John Doe",
  date_of_death: "2024-01-15",
  claimant_national_id: "ID-456",
  relationship: "spouse"
});

// Get claim status
await claimsAPI.getClaimStatus(claimId);
```

## Integrated Pages

### 1. Login (`src/pages/Login.tsx`)
- **Endpoint**: `POST /api/v1/auth/login`
- **Features**: 
  - Username/password authentication
  - Automatic token storage
  - Redirect to dashboard on success
  - Error handling with user feedback

### 2. Submit Claim (`src/pages/SubmitClaim.tsx`)
- **Endpoint**: `POST /api/v1/claims/`
- **Features**:
  - Form validation
  - Claim submission to backend
  - Redirect to claim details on success
  - API error handling

### 3. Claim Details (`src/pages/ClaimDetails.tsx`)
- **Endpoint**: `GET /api/v1/claims/{claim_id}`
- **Features**:
  - Loads claim data on component mount
  - Loading and error states
  - Displays claim status and decision

## Backend API Endpoints

### Authentication Endpoints

```
POST /api/v1/auth/login
  Request: { username, password }
  Response: { access_token, refresh_token, token_type, expires_in }

POST /api/v1/auth/register
  Request: { username, email, password, full_name }
  Response: UserResponse

GET /api/v1/auth/me
  Response: UserResponse

POST /api/v1/auth/refresh
  Request: { refresh_token }
  Response: { access_token, ... }
```

### Claims Endpoints

```
POST /api/v1/claims/
  Request: {
    deceased_national_id,
    deceased_full_name,
    date_of_death,
    claimant_national_id,
    relationship
  }
  Response: ClaimSubmissionResponse

GET /api/v1/claims/{claim_id}
  Response: ClaimStatusResponse

GET /api/v1/claims/
  Query params: skip, limit, status
  Response: { claims: [], total: number }

GET /api/v1/claims/investigation/pending
  Query params: skip, limit
  Response: { claims: [], total: number }

POST /api/v1/claims/{claim_id}/investigation
  Request: { decision, notes }
  Response: {}
```

### Admin Endpoints

```
GET /api/v1/admin/statistics
  Response: {}

GET /api/v1/admin/audit-logs
  Query params: skip, limit
  Response: {}
```

## Error Handling

The API client automatically handles errors:

1. **401 Unauthorized** - Clears tokens and redirects to login
2. **Other Errors** - Returns error object with message
3. **Network Errors** - Returns error message

Pages handle errors gracefully with user-friendly error messages:

```typescript
try {
  await authAPI.login(username, password);
} catch (err) {
  const message = err instanceof Error 
    ? err.message 
    : (err as ApiError).message;
  setError(message);
}
```

## CORS Configuration

The backend is configured with CORS middleware allowing all origins:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

⚠️ **Production Note**: Change `allow_origins` to specific domain(s) for production.

## Running the Application

### Development

1. **Backend**:
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Frontend**:
   ```bash
   cd frontend/claim-keeper-system
   npm run dev
   ```

3. Access the frontend at `http://localhost:5173`

### Production Build

```bash
npm run build
npm run preview
```

## Testing API Calls

### Using cURL

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password"}'

# Submit claim with token
curl -X POST http://localhost:8000/api/v1/claims/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"deceased_national_id":"123","..."}'
```

### Using Swagger UI

Navigate to `http://localhost:8000/docs` for interactive API documentation.

## Future Enhancements

- [ ] Implement token refresh endpoint integration
- [ ] Add request/response interceptors for logging
- [ ] Add retry logic for failed requests
- [ ] Implement caching strategy
- [ ] Add WebSocket support for real-time updates
- [ ] Add multi-language support with API localization
