import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import StatusBadge, { ClaimStatus } from "@/components/common/StatusBadge";
import {
  FileText,
  Search,
  Filter,
  AlertTriangle,
  Clock,
  Eye,
  RefreshCw,
  Loader,
  AlertCircle,
} from "lucide-react";
import { claimsAPI, ClaimStatusResponse, ApiError } from "@/lib/api";

const InvestigatorDashboard = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [claims, setClaims] = useState<ClaimStatusResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");

  const fetchClaims = async () => {
    setLoading(true);
    setError("");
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

  useEffect(() => {
    fetchClaims();
  }, []);

  const filteredClaims = claims.filter((claim) => {
    const matchesSearch =
      claim.claim_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
      claim.claimant_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      claim.deceased_national_id.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesStatus = statusFilter === "all" || claim.status === statusFilter;

    return matchesSearch && matchesStatus;
  });

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const stats = {
    total: claims.length,
    flagged: claims.filter((c) => c.status === "flagged").length,
    approved: claims.filter((c) => c.status === "approved").length,
    pending: claims.filter((c) => c.status === "pending").length,
  };

  return (
    <div className="min-h-screen flex flex-col bg-muted/30">
      <Header />

      <main className="flex-1 py-8">
        <div className="container">
          {/* Page Header */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
            <div>
              <h1 className="text-2xl font-bold mb-1">Investigator Dashboard</h1>
              <p className="text-muted-foreground">
                Review and process flagged and pending claims
              </p>
            </div>
            <Button variant="outline" size="sm" onClick={fetchClaims} disabled={loading}>
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? "animate-spin" : ""}`} />
              Refresh Data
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
                  <p className="text-2xl font-bold">{stats.total}</p>
                  <p className="text-xs text-muted-foreground">Total Claims</p>
                </div>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-info/10 flex items-center justify-center">
                  <AlertTriangle className="h-5 w-5 text-info" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{stats.flagged}</p>
                  <p className="text-xs text-muted-foreground">Flagged</p>
                </div>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-success/10 flex items-center justify-center">
                  <FileText className="h-5 w-5 text-success" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{stats.approved}</p>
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
                  <p className="text-2xl font-bold">{stats.pending}</p>
                  <p className="text-xs text-muted-foreground">Pending</p>
                </div>
              </div>
            </div>
          </div>

          {/* Filters */}
          <div className="flex flex-col md:flex-row gap-4 mb-6">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search by claim number, name, or ID..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
            <div className="flex gap-3">
              <Select value={statusFilter} onValueChange={setStatusFilter}>
                <SelectTrigger className="w-[160px]">
                  <Filter className="h-4 w-4 mr-2" />
                  <SelectValue placeholder="Status" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Statuses</SelectItem>
                  <SelectItem value="flagged">Flagged</SelectItem>
                  <SelectItem value="pending">Pending</SelectItem>
                  <SelectItem value="approved">Approved</SelectItem>
                  <SelectItem value="rejected">Rejected</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* Error State */}
          {error && !loading && (
            <div className="p-4 rounded-lg bg-destructive/10 border border-destructive/30 flex items-start gap-3 mb-6">
              <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
              <p className="text-sm text-destructive">{error}</p>
            </div>
          )}

          {/* Loading State */}
          {loading && (
            <div className="flex flex-col items-center justify-center py-12">
              <Loader className="h-8 w-8 animate-spin text-primary mb-3" />
              <p className="text-muted-foreground">Loading claims...</p>
            </div>
          )}

          {/* Claims Table */}
          {!loading && (
            <div className="bg-card rounded-xl border border-border shadow-gov-card overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-muted/50">
                    <tr>
                      <th className="text-left p-4 text-sm font-semibold text-muted-foreground">
                        Claim Number
                      </th>
                      <th className="text-left p-4 text-sm font-semibold text-muted-foreground">
                        Deceased ID / Claimant
                      </th>
                      <th className="text-left p-4 text-sm font-semibold text-muted-foreground">
                        Status
                      </th>
                      <th className="text-left p-4 text-sm font-semibold text-muted-foreground">
                        Decision
                      </th>
                      <th className="text-left p-4 text-sm font-semibold text-muted-foreground">
                        Submitted
                      </th>
                      <th className="text-right p-4 text-sm font-semibold text-muted-foreground">
                        Actions
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {filteredClaims.map((claim) => (
                      <tr key={claim.claim_id} className="hover:bg-muted/30 transition-colors">
                        <td className="p-4">
                          <p className="font-medium">{claim.claim_number}</p>
                        </td>
                        <td className="p-4">
                          <div>
                            <p className="font-medium">{claim.deceased_national_id}</p>
                            <p className="text-xs text-muted-foreground">
                              Claimant: {claim.claimant_name}
                            </p>
                          </div>
                        </td>
                        <td className="p-4">
                          <StatusBadge status={claim.status as ClaimStatus} size="sm" />
                        </td>
                        <td className="p-4">
                          <span className="text-sm text-muted-foreground">
                            {claim.final_decision || "-"}
                          </span>
                        </td>
                        <td className="p-4">
                          <p className="text-sm text-muted-foreground">
                            {formatDate(claim.submission_date)}
                          </p>
                        </td>
                        <td className="p-4 text-right">
                          <Button variant="outline" size="sm" asChild>
                            <Link to={`/investigator/claim/${claim.claim_id}`}>
                              <Eye className="h-4 w-4 mr-1" />
                              Review
                            </Link>
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {filteredClaims.length === 0 && (
                <div className="p-12 text-center">
                  <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No claims found</h3>
                  <p className="text-muted-foreground">
                    No claims match your current filter criteria.
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default InvestigatorDashboard;
