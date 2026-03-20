import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import StatusBadge, { ClaimStatus } from "@/components/common/StatusBadge";
import {
  FileText,
  Plus,
  Search,
  Clock,
  Eye,
  Calendar,
  User,
  ChevronRight,
  Loader,
  AlertCircle,
} from "lucide-react";
import { claimsAPI, ClaimStatusResponse, ApiError } from "@/lib/api";
import ClaimChat from "@/components/ClaimChat";

const ClaimantDashboard = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [claims, setClaims] = useState<ClaimStatusResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    const fetchClaims = async () => {
      try {
        const response = await claimsAPI.getUserClaims();
        setClaims(response.claims);
      } catch (err) {
        const apiError = err as ApiError | Error;
        const message = apiError instanceof Error
          ? apiError.message
          : (apiError as ApiError).message || "Failed to fetch claims";
        setError(message);
      } finally {
        setLoading(false);
      }
    };

    fetchClaims();
  }, []);

  const filteredClaims = claims.filter(
    (claim) =>
      claim.claim_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
      claim.claimant_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      claim.deceased_national_id.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  const statusCounts = {
    total: claims.length,
    approved: claims.filter((c) => c.status === "approved").length,
    pending: claims.filter((c) => c.status === "pending").length,
    flagged: claims.filter((c) => c.status === "flagged").length,
  };

  return (
    <div className="min-h-screen flex flex-col bg-muted/30">
      <Header />

      <main className="flex-1 py-8">
        <div className="container">
          {/* Page Header */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
            <div>
              <h1 className="text-2xl font-bold mb-1">My Claims</h1>
              <p className="text-muted-foreground">
                Track and manage your benefit claim submissions
              </p>
            </div>
            <Button variant="gov-primary" asChild>
              <Link to="/submit-claim">
                <Plus className="h-4 w-4 mr-2" />
                Submit New Claim
              </Link>
            </Button>
          </div>

          {/* Stats Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-card rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center">
                  <FileText className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{statusCounts.total}</p>
                  <p className="text-xs text-muted-foreground">Total Claims</p>
                </div>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-success/10 flex items-center justify-center">
                  <FileText className="h-5 w-5 text-success" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{statusCounts.approved}</p>
                  <p className="text-xs text-muted-foreground">Approved</p>
                </div>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-warning/10 flex items-center justify-center">
                  <Clock className="h-5 w-5 text-warning" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{statusCounts.pending}</p>
                  <p className="text-xs text-muted-foreground">Pending</p>
                </div>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-info/10 flex items-center justify-center">
                  <FileText className="h-5 w-5 text-info" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{statusCounts.flagged}</p>
                  <p className="text-xs text-muted-foreground">Under Review</p>
                </div>
              </div>
            </div>
          </div>

          {/* Search */}
          <div className="mb-6">
            <div className="relative max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search by claim number, name, or ID..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>

          {/* Loading State */}
          {loading && (
            <div className="flex flex-col items-center justify-center py-12">
              <Loader className="h-8 w-8 animate-spin text-primary mb-3" />
              <p className="text-muted-foreground">Loading your claims...</p>
            </div>
          )}

          {/* Error State */}
          {error && !loading && (
            <div className="p-4 rounded-lg bg-destructive/10 border border-destructive/30 flex items-start gap-3 mb-6">
              <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
              <p className="text-sm text-destructive">{error}</p>
            </div>
          )}

          {/* Claims List */}
          {!loading && (
            <div className="space-y-4">
              {filteredClaims.length === 0 ? (
                <div className="bg-card rounded-lg border border-border p-12 text-center">
                  <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No claims found</h3>
                  <p className="text-muted-foreground mb-6">
                    {searchQuery
                      ? "No claims match your search criteria."
                      : "You haven't submitted any claims yet."}
                  </p>
                  {!searchQuery && (
                    <Button variant="gov-primary" asChild>
                      <Link to="/submit-claim">
                        <Plus className="h-4 w-4 mr-2" />
                        Submit Your First Claim
                      </Link>
                    </Button>
                  )}
                </div>
              ) : (
                filteredClaims.map((claim) => (
                  <div
                    key={claim.claim_id}
                    className="bg-card rounded-lg border border-border hover:border-primary/30 transition-colors"
                  >
                    <div className="p-6">
                      <div className="flex flex-col lg:flex-row lg:items-center gap-6">
                        {/* Claim Info */}
                        <div className="flex-1">
                          <div className="flex items-start justify-between mb-3">
                            <div>
                              <div className="flex items-center gap-3 mb-1">
                                <h3 className="font-semibold">{claim.claim_number}</h3>
                                <StatusBadge status={claim.status as ClaimStatus} size="sm" />
                              </div>
                              <p className="text-sm text-muted-foreground flex items-center gap-4">
                                <span className="flex items-center gap-1">
                                  <User className="h-3.5 w-3.5" />
                                  {claim.claimant_name}
                                </span>
                                <span className="flex items-center gap-1">
                                  <Calendar className="h-3.5 w-3.5" />
                                  {formatDate(claim.submission_date)}
                                </span>
                              </p>
                            </div>
                          </div>

                          {/* Decision Info */}
                          {claim.final_decision && (
                            <div className="mt-2">
                              <p className="text-xs text-muted-foreground">
                                Decision: <span className="font-medium">{claim.final_decision}</span>
                                {claim.decision_reason && ` - ${claim.decision_reason}`}
                              </p>
                            </div>
                          )}
                        </div>

                        {/* Action */}
                        <div className="flex-shrink-0">
                          <Button variant="outline" size="sm" asChild>
                            <Link to={`/claim/${claim.claim_id}`}>
                              <Eye className="h-4 w-4 mr-2" />
                              View Details
                              <ChevronRight className="h-4 w-4 ml-1" />
                            </Link>
                          </Button>
                        </div>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      </main>

      <Footer />
      <ClaimChat />
    </div>
  );
};

export default ClaimantDashboard;
