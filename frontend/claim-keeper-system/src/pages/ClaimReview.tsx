import { useState, useEffect } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import StatusBadge, { ClaimStatus } from "@/components/common/StatusBadge";
import StageIndicator, { Stage } from "@/components/common/StageIndicator";
import {
  ArrowLeft,
  Calendar,
  User,
  IdCard,
  Users,
  Shield,
  Brain,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Flag,
  FileText,
  BarChart3,
  Loader,
  AlertCircle,
} from "lucide-react";
import { claimsAPI, ClaimStatusResponse, ClaimRiskDetails, ApiError } from "@/lib/api";

const ClaimReview = () => {
  const { claimId } = useParams();
  const navigate = useNavigate();
  const [notes, setNotes] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [claim, setClaim] = useState<ClaimStatusResponse | null>(null);
  const [riskDetails, setRiskDetails] = useState<ClaimRiskDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");
  const [submitError, setSubmitError] = useState<string>("");
  const [submitSuccess, setSubmitSuccess] = useState<string>("");

  useEffect(() => {
    const fetchData = async () => {
      if (!claimId) {
        setError("Claim ID not found");
        setLoading(false);
        return;
      }

      try {
        const [claimData, riskData] = await Promise.allSettled([
          claimsAPI.getClaimStatus(claimId),
          claimsAPI.getClaimRiskDetails(claimId),
        ]);

        if (claimData.status === "fulfilled") {
          setClaim(claimData.value);
        } else {
          setError("Failed to load claim details");
          setLoading(false);
          return;
        }

        if (riskData.status === "fulfilled") {
          setRiskDetails(riskData.value);
        }
      } catch (err) {
        const apiError = err as ApiError | Error;
        const message = apiError instanceof Error
          ? apiError.message
          : (apiError as ApiError).message || "Failed to fetch claim";
        setError(message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [claimId]);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  };

  const handleDecision = async (decision: "approved" | "rejected" | "flagged") => {
    if (!claimId) return;
    setIsSubmitting(true);
    setSubmitError("");
    setSubmitSuccess("");

    const decisionLabels = { approved: "Approve", rejected: "Reject", flagged: "Flag for review" };

    try {
      await claimsAPI.submitInvestigationReview(claimId, {
        notes: notes,
        new_status: decision,
        investigator_decision: `${decisionLabels[decision]}${notes ? `: ${notes}` : ""}`,
      });
      setSubmitSuccess(`Claim successfully ${decision}.`);
      setTimeout(() => navigate("/investigator"), 1500);
    } catch (err) {
      const apiError = err as ApiError | Error;
      const message = apiError instanceof Error
        ? apiError.message
        : (apiError as ApiError).message || "Failed to submit decision";
      setSubmitError(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col bg-muted/30">
        <Header />
        <main className="flex-1 py-8 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <Loader className="h-8 w-8 animate-spin text-primary" />
            <p className="text-muted-foreground">Loading claim for review...</p>
          </div>
        </main>
      </div>
    );
  }

  if (error || !claim) {
    return (
      <div className="min-h-screen flex flex-col bg-muted/30">
        <Header />
        <main className="flex-1 py-8">
          <div className="container">
            <Button variant="ghost" asChild className="mb-6">
              <Link to="/investigator">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Dashboard
              </Link>
            </Button>
            <div className="p-6 rounded-lg bg-destructive/10 border border-destructive/30 flex items-start gap-4">
              <AlertCircle className="h-6 w-6 text-destructive flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-destructive mb-1">Error Loading Claim</h3>
                <p className="text-sm text-destructive/80">{error}</p>
              </div>
            </div>
          </div>
        </main>
      </div>
    );
  }

  const PIPELINE_STAGES = [
    { id: 1, key: "stage_1_validation", name: "Validation" },
    { id: 2, key: "stage_2_internal_verify", name: "Internal Verify" },
    { id: 3, key: "stage_3_registry_verify", name: "Registry Verify" },
    { id: 4, key: "stage_4_risk_identify", name: "Risk Identify" },
    { id: 5, key: "stage_5_risk_scoring", name: "Risk Scoring" },
    { id: 6, key: "stage_6_ai_fraud", name: "AI Fraud" },
    { id: 7, key: "stage_7_decision_engine", name: "Decision" },
    { id: 8, key: "stage_8_decision_outcome", name: "Outcome" },
    { id: 9, key: "stage_9_audit", name: "Audit" },
  ];

  const buildStages = (): Stage[] => {
    const logMap = new Map<string, string>();
    for (const log of riskDetails?.processing_logs || []) {
      logMap.set(log.stage, log.status);
    }
    return PIPELINE_STAGES.map((s) => {
      const logStatus = logMap.get(s.key);
      let status: Stage["status"] = "pending";
      if (logStatus === "success") status = "complete";
      else if (logStatus === "failure") status = "error";
      else if (logStatus === "warning") status = "active";
      return { id: s.id, name: s.name, status };
    });
  };

  const stages = buildStages();
  const currentStage = stages.filter((s) => s.status === "complete").length;

  const riskScores = riskDetails?.risk_scores;
  const riskIndicators = riskDetails?.risk_indicators || [];
  const processingLogs = riskDetails?.processing_logs || [];

  return (
    <div className="min-h-screen flex flex-col bg-muted/30">
      <Header />

      <main className="flex-1 py-8">
        <div className="container">
          {/* Back Link */}
          <Button variant="ghost" asChild className="mb-6">
            <Link to="/investigator">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Link>
          </Button>

          <div className="grid lg:grid-cols-3 gap-6">
            {/* Main Content */}
            <div className="lg:col-span-2 space-y-6">
              {/* Claim Header */}
              <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                <div className="flex items-start justify-between mb-6">
                  <div>
                    <div className="flex items-center gap-3 mb-1">
                      <h1 className="text-2xl font-bold">{claim.claim_number}</h1>
                      <StatusBadge status={claim.status as ClaimStatus} size="lg" />
                    </div>
                    <p className="text-muted-foreground">
                      Submitted {formatDate(claim.submission_date)}
                    </p>
                  </div>
                </div>

                {/* Quick Info Grid */}
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-3">
                    <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
                      Deceased
                    </h3>
                    <div className="space-y-2">
                      <p className="flex items-center gap-2">
                        <IdCard className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">{claim.deceased_national_id}</span>
                      </p>
                    </div>
                  </div>
                  <div className="space-y-3">
                    <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
                      Claimant
                    </h3>
                    <div className="space-y-2">
                      <p className="flex items-center gap-2">
                        <User className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">{claim.claimant_name}</span>
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Decision Info */}
              {claim.final_decision && (
                <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                  <h2 className="text-lg font-semibold mb-2 flex items-center gap-2">
                    <FileText className="h-5 w-5 text-primary" />
                    Current Decision
                  </h2>
                  <p className="font-medium">{claim.final_decision}</p>
                  {claim.decision_reason && (
                    <p className="text-sm text-muted-foreground mt-1">{claim.decision_reason}</p>
                  )}
                </div>
              )}

              {/* Risk Indicators */}
              {riskIndicators.length > 0 && (
                <div className="bg-card rounded-xl border border-warning/30 shadow-gov-card p-6">
                  <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                    <AlertTriangle className="h-5 w-5 text-warning" />
                    Risk Indicators
                  </h2>
                  <div className="space-y-3">
                    {riskIndicators.map((indicator: any, index: number) => (
                      <div
                        key={index}
                        className={`p-3 rounded-lg flex items-start gap-3 ${
                          indicator.severity === "high"
                            ? "bg-destructive/5 border border-destructive/20"
                            : "bg-warning/5 border border-warning/20"
                        }`}
                      >
                        <AlertTriangle
                          className={`h-4 w-4 mt-0.5 ${
                            indicator.severity === "high" ? "text-destructive" : "text-warning"
                          }`}
                        />
                        <div>
                          <p className="text-sm font-medium">{indicator.indicator_type}</p>
                          {indicator.details && (
                            <p className="text-xs text-muted-foreground mt-1">{indicator.details}</p>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Risk Scores */}
              {riskScores && (
                <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                  <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                    <Brain className="h-5 w-5 text-primary" />
                    Risk Assessment
                  </h2>
                  <div className="grid md:grid-cols-3 gap-4">
                    {riskScores.rule_based_score !== undefined && (
                      <div className="p-4 rounded-lg bg-muted/30">
                        <p className="text-xs text-muted-foreground mb-1">Rule-Based Score</p>
                        <p className="text-xl font-bold">{riskScores.rule_based_score}</p>
                      </div>
                    )}
                    {riskScores.ai_fraud_score !== undefined && (
                      <div className="p-4 rounded-lg bg-muted/30">
                        <p className="text-xs text-muted-foreground mb-1">AI Fraud Score</p>
                        <p className="text-xl font-bold">{riskScores.ai_fraud_score}%</p>
                      </div>
                    )}
                    {riskScores.combined_score !== undefined && (
                      <div className="p-4 rounded-lg bg-muted/30">
                        <p className="text-xs text-muted-foreground mb-1">Combined Score</p>
                        <p className={`text-xl font-bold ${
                          riskScores.combined_score > 50 ? "text-destructive" :
                          riskScores.combined_score > 25 ? "text-warning" : "text-success"
                        }`}>
                          {riskScores.combined_score}
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Processing Logs */}
              {processingLogs.length > 0 && (
                <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                  <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                    <Shield className="h-5 w-5 text-primary" />
                    Processing History
                  </h2>
                  <div className="space-y-3">
                    {processingLogs.map((log: any, index: number) => (
                      <div key={index} className="flex gap-4">
                        <div className="flex flex-col items-center">
                          <div className={`h-3 w-3 rounded-full ${
                            log.status === "success" ? "bg-success" :
                            log.status === "failure" ? "bg-destructive" : "bg-warning"
                          }`} />
                          {index < processingLogs.length - 1 && (
                            <div className="w-px flex-1 bg-border" />
                          )}
                        </div>
                        <div className="pb-4">
                          <p className="text-xs text-muted-foreground">
                            {new Date(log.timestamp).toLocaleString()}
                          </p>
                          <p className="font-medium text-sm">{log.stage}</p>
                          <p className="text-sm text-muted-foreground">{log.action}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Sidebar */}
            <div className="space-y-6">
              {/* Pipeline Progress */}
              {processingLogs.length > 0 && (
                <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                  <h3 className="font-semibold mb-4 flex items-center gap-2">
                    <Shield className="h-5 w-5 text-primary" />
                    Pipeline Progress
                  </h3>
                  <StageIndicator
                    stages={stages}
                    currentStage={currentStage}
                    orientation="vertical"
                    compact
                  />
                </div>
              )}

              {/* Risk Summary */}
              {riskScores && (
                <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                  <h3 className="font-semibold mb-4 flex items-center gap-2">
                    <BarChart3 className="h-5 w-5 text-primary" />
                    Risk Summary
                  </h3>
                  <div className="text-center mb-4">
                    <p className={`text-4xl font-bold ${
                      (riskScores.combined_score || 0) > 50 ? "text-destructive" :
                      (riskScores.combined_score || 0) > 25 ? "text-warning" : "text-success"
                    }`}>
                      {riskScores.combined_score || 0}
                    </p>
                    <p className="text-xs text-muted-foreground">Combined Risk Score</p>
                  </div>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Risk Indicators</span>
                      <span className="font-medium">{riskIndicators.length}</span>
                    </div>
                    {riskScores.risk_level && (
                      <div className="flex justify-between">
                        <span className="text-muted-foreground">Risk Level</span>
                        <span className="font-medium capitalize">{riskScores.risk_level}</span>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Decision Actions */}
              <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
                <h3 className="font-semibold mb-4">Investigation Decision</h3>

                {submitSuccess && (
                  <div className="p-3 rounded-md bg-success/10 border border-success/30 mb-4">
                    <p className="text-sm text-success font-medium flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4" />
                      {submitSuccess}
                    </p>
                  </div>
                )}

                {submitError && (
                  <div className="p-3 rounded-md bg-destructive/10 border border-destructive/30 mb-4">
                    <p className="text-sm text-destructive font-medium flex items-center gap-2">
                      <AlertCircle className="h-4 w-4" />
                      {submitError}
                    </p>
                  </div>
                )}

                <div className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="notes">Investigation Notes</Label>
                    <Textarea
                      id="notes"
                      placeholder="Add your investigation notes..."
                      value={notes}
                      onChange={(e) => setNotes(e.target.value)}
                      rows={4}
                    />
                  </div>
                  <div className="grid grid-cols-1 gap-2">
                    <Button
                      variant="success"
                      onClick={() => handleDecision("approved")}
                      disabled={isSubmitting}
                      className="w-full"
                    >
                      <CheckCircle2 className="h-4 w-4 mr-2" />
                      Approve Claim
                    </Button>
                    <Button
                      variant="destructive"
                      onClick={() => handleDecision("rejected")}
                      disabled={isSubmitting}
                      className="w-full"
                    >
                      <XCircle className="h-4 w-4 mr-2" />
                      Reject Claim
                    </Button>
                    <Button
                      variant="warning"
                      onClick={() => handleDecision("flagged")}
                      disabled={isSubmitting}
                      className="w-full"
                    >
                      <Flag className="h-4 w-4 mr-2" />
                      Flag for Further Review
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default ClaimReview;
