import { useState, useEffect } from "react";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import {
  FileText,
  CheckCircle,
  XCircle,
  AlertTriangle,
  RefreshCw,
  Loader,
  AlertCircle,
  Database,
  Server,
  Activity,
  TrendingUp,
  ShieldAlert,
  Clock,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { adminAPI, ApiError } from "@/lib/api";

interface SummaryReport {
  total_claims: number;
  status_distribution: Record<string, number>;
  avg_risk_score: number;
  approval_rate: number;
  rejection_rate: number;
}

interface FraudTrends {
  indicator_counts: Record<string, number>;
  severity_distribution: Record<string, number>;
  top_fraud_indicators: Array<{ indicator_type: string; count: number }>;
}

interface SystemHealth {
  database: { status: string; message?: string };
  ml_model: { status: string; message?: string };
  mongodb: { status: string; message?: string };
}

interface AuditLog {
  id: string;
  claim_id: string;
  stage: string;
  action: string;
  status: string;
  timestamp: string;
}

const StatusDot = ({ status }: { status: string }) => {
  const isOk = status === "healthy" || status === "ok" || status === "loaded";
  return (
    <span
      className={`inline-block h-2.5 w-2.5 rounded-full mr-2 ${
        isOk ? "bg-green-500" : "bg-red-500"
      }`}
    />
  );
};

const AdminDashboard = () => {
  const [summary, setSummary] = useState<SummaryReport | null>(null);
  const [fraudTrends, setFraudTrends] = useState<FraudTrends | null>(null);
  const [health, setHealth] = useState<SystemHealth | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");

  const fetchData = async () => {
    setLoading(true);
    setError("");
    try {
      const [summaryData, trendsData, healthData, logsData] = await Promise.allSettled([
        adminAPI.getSummaryReport(),
        adminAPI.getFraudTrends(),
        adminAPI.getSystemHealth(),
        adminAPI.getAuditLogs(1, 10),
      ]);

      if (summaryData.status === "fulfilled") setSummary(summaryData.value);
      if (trendsData.status === "fulfilled") setFraudTrends(trendsData.value);
      if (healthData.status === "fulfilled") setHealth(healthData.value);
      if (logsData.status === "fulfilled") {
        setAuditLogs(logsData.value?.logs || logsData.value?.audit_logs || []);
      }
    } catch (err) {
      const apiError = err as ApiError | Error;
      setError(
        apiError instanceof Error
          ? apiError.message
          : (apiError as ApiError).message || "Failed to load dashboard data"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const statusCards = summary
    ? [
        {
          label: "Total Claims",
          value: summary.total_claims,
          icon: FileText,
          color: "text-primary",
          bg: "bg-primary/10",
        },
        {
          label: "Approved",
          value: summary.status_distribution?.approved ?? 0,
          icon: CheckCircle,
          color: "text-green-600",
          bg: "bg-green-100",
        },
        {
          label: "Rejected",
          value: summary.status_distribution?.rejected ?? 0,
          icon: XCircle,
          color: "text-red-600",
          bg: "bg-red-100",
        },
        {
          label: "Flagged",
          value: summary.status_distribution?.flagged ?? 0,
          icon: AlertTriangle,
          color: "text-yellow-600",
          bg: "bg-yellow-100",
        },
      ]
    : [];

  return (
    <div className="min-h-screen flex flex-col bg-muted/30">
      <Header />

      <main className="flex-1 py-8">
        <div className="container">
          {/* Page Header */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
            <div>
              <h1 className="text-2xl font-bold mb-1">Admin Dashboard</h1>
              <p className="text-muted-foreground">
                System overview, fraud analytics, and operational health
              </p>
            </div>
            <Button variant="outline" size="sm" onClick={fetchData} disabled={loading}>
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? "animate-spin" : ""}`} />
              Refresh
            </Button>
          </div>

          {/* Error */}
          {error && !loading && (
            <div className="p-4 rounded-lg bg-destructive/10 border border-destructive/30 flex items-start gap-3 mb-6">
              <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
              <p className="text-sm text-destructive">{error}</p>
            </div>
          )}

          {/* Loading */}
          {loading && (
            <div className="flex flex-col items-center justify-center py-16">
              <Loader className="h-8 w-8 animate-spin text-primary mb-3" />
              <p className="text-muted-foreground">Loading dashboard...</p>
            </div>
          )}

          {!loading && (
            <>
              {/* Claims Summary Cards */}
              {summary && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
                  {statusCards.map((card) => (
                    <div key={card.label} className="bg-card rounded-lg border border-border p-4">
                      <div className="flex items-center gap-3">
                        <div className={`h-10 w-10 rounded-lg ${card.bg} flex items-center justify-center`}>
                          <card.icon className={`h-5 w-5 ${card.color}`} />
                        </div>
                        <div>
                          <p className="text-2xl font-bold">{card.value}</p>
                          <p className="text-xs text-muted-foreground">{card.label}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Rates + Avg Score */}
              {summary && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
                  <div className="bg-card rounded-lg border border-border p-5">
                    <div className="flex items-center gap-2 mb-2">
                      <TrendingUp className="h-4 w-4 text-green-600" />
                      <span className="text-sm font-medium text-muted-foreground">Approval Rate</span>
                    </div>
                    <p className="text-3xl font-bold text-green-600">
                      {(summary.approval_rate * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div className="bg-card rounded-lg border border-border p-5">
                    <div className="flex items-center gap-2 mb-2">
                      <XCircle className="h-4 w-4 text-red-600" />
                      <span className="text-sm font-medium text-muted-foreground">Rejection Rate</span>
                    </div>
                    <p className="text-3xl font-bold text-red-600">
                      {(summary.rejection_rate * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div className="bg-card rounded-lg border border-border p-5">
                    <div className="flex items-center gap-2 mb-2">
                      <Activity className="h-4 w-4 text-primary" />
                      <span className="text-sm font-medium text-muted-foreground">Avg Risk Score</span>
                    </div>
                    <p className="text-3xl font-bold text-primary">
                      {summary.avg_risk_score?.toFixed(1) ?? "—"}
                    </p>
                  </div>
                </div>
              )}

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                {/* System Health */}
                <div className="bg-card rounded-xl border border-border p-6">
                  <div className="flex items-center gap-2 mb-5">
                    <Server className="h-5 w-5 text-primary" />
                    <h2 className="text-lg font-semibold">System Health</h2>
                  </div>
                  {health ? (
                    <div className="space-y-4">
                      {[
                        { label: "Database (Supabase)", key: "database", icon: Database },
                        { label: "ML Fraud Model", key: "ml_model", icon: ShieldAlert },
                        { label: "MongoDB (Civil Registry)", key: "mongodb", icon: Database },
                      ].map(({ label, key, icon: Icon }) => {
                        const svc = health[key as keyof SystemHealth];
                        return (
                          <div key={key} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                            <div className="flex items-center gap-2">
                              <Icon className="h-4 w-4 text-muted-foreground" />
                              <span className="text-sm font-medium">{label}</span>
                            </div>
                            <div className="flex items-center">
                              <StatusDot status={svc?.status || ""} />
                              <span className={`text-sm capitalize ${
                                svc?.status === "healthy" || svc?.status === "ok" || svc?.status === "loaded"
                                  ? "text-green-600"
                                  : "text-red-600"
                              }`}>
                                {svc?.status || "unknown"}
                              </span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <p className="text-sm text-muted-foreground">Health data unavailable</p>
                  )}
                </div>

                {/* Top Fraud Indicators */}
                <div className="bg-card rounded-xl border border-border p-6">
                  <div className="flex items-center gap-2 mb-5">
                    <ShieldAlert className="h-5 w-5 text-primary" />
                    <h2 className="text-lg font-semibold">Top Fraud Indicators</h2>
                  </div>
                  {fraudTrends?.top_fraud_indicators?.length ? (
                    <div className="space-y-3">
                      {fraudTrends.top_fraud_indicators.slice(0, 6).map((item, idx) => (
                        <div key={idx} className="flex items-center justify-between">
                          <span className="text-sm text-muted-foreground truncate max-w-[200px]">
                            {item.indicator_type.replace(/_/g, " ")}
                          </span>
                          <span className="text-sm font-semibold bg-muted px-2 py-0.5 rounded">
                            {item.count}
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-sm text-muted-foreground">No fraud data available</p>
                  )}
                </div>
              </div>

              {/* Recent Audit Logs */}
              <div className="bg-card rounded-xl border border-border overflow-hidden">
                <div className="px-6 py-4 border-b border-border flex items-center gap-2">
                  <Clock className="h-5 w-5 text-primary" />
                  <h2 className="text-lg font-semibold">Recent Audit Logs</h2>
                </div>
                {auditLogs.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead className="bg-muted/50">
                        <tr>
                          <th className="text-left p-4 text-sm font-semibold text-muted-foreground">Stage</th>
                          <th className="text-left p-4 text-sm font-semibold text-muted-foreground">Action</th>
                          <th className="text-left p-4 text-sm font-semibold text-muted-foreground">Status</th>
                          <th className="text-left p-4 text-sm font-semibold text-muted-foreground">Timestamp</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-border">
                        {auditLogs.map((log, idx) => (
                          <tr key={log.id || idx} className="hover:bg-muted/30 transition-colors">
                            <td className="p-4">
                              <span className="text-xs font-mono bg-muted px-2 py-1 rounded">
                                {log.stage}
                              </span>
                            </td>
                            <td className="p-4 text-sm">{log.action}</td>
                            <td className="p-4">
                              <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                                log.status === "success"
                                  ? "bg-green-100 text-green-700"
                                  : log.status === "failure"
                                  ? "bg-red-100 text-red-700"
                                  : "bg-muted text-muted-foreground"
                              }`}>
                                {log.status}
                              </span>
                            </td>
                            <td className="p-4 text-sm text-muted-foreground">
                              {log.timestamp ? formatDate(log.timestamp) : "—"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="p-8 text-center">
                    <Clock className="h-10 w-10 text-muted-foreground mx-auto mb-3" />
                    <p className="text-muted-foreground text-sm">No audit logs available</p>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default AdminDashboard;
