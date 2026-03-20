import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "@/contexts/AuthContext";
import ProtectedRoute from "@/components/ProtectedRoute";
import Index from "./pages/Index";
import Login from "./pages/Login";
import Register from "./pages/Register";
import SubmitClaim from "./pages/SubmitClaim";
import ClaimantDashboard from "./pages/ClaimantDashboard";
import ClaimDetails from "./pages/ClaimDetails";
import InvestigatorDashboard from "./pages/InvestigatorDashboard";
import ClaimReview from "./pages/ClaimReview";
import RegisterContributor from "./pages/RegisterContributor";
import AdminDashboard from "./pages/AdminDashboard";
import RegistryDashboard from "./pages/registry/RegistryDashboard";
import AddCitizen from "./pages/registry/AddCitizen";
import CitizenDetails from "./pages/registry/CitizenDetails";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/" element={<Index />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route
              path="/submit-claim"
              element={
                <ProtectedRoute>
                  <SubmitClaim />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <ClaimantDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/claim/:claimId"
              element={
                <ProtectedRoute>
                  <ClaimDetails />
                </ProtectedRoute>
              }
            />
            <Route
              path="/investigator"
              element={
                <ProtectedRoute allowedRoles={["investigator", "admin"]}>
                  <InvestigatorDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/investigator/claim/:claimId"
              element={
                <ProtectedRoute allowedRoles={["investigator", "admin"]}>
                  <ClaimReview />
                </ProtectedRoute>
              }
            />
            <Route
              path="/register-contributor"
              element={
                <ProtectedRoute allowedRoles={["operator", "admin"]}>
                  <RegisterContributor />
                </ProtectedRoute>
              }
            />
            {/* Civil Registry Portal (auth required) */}
            <Route
              path="/registry"
              element={
                <ProtectedRoute>
                  <RegistryDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/registry/add"
              element={
                <ProtectedRoute>
                  <AddCitizen />
                </ProtectedRoute>
              }
            />
            <Route
              path="/registry/citizen/:nationalId"
              element={
                <ProtectedRoute>
                  <CitizenDetails />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute allowedRoles={["admin"]}>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
