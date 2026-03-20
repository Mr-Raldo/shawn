import { useParams, Link } from "react-router-dom";
import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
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
  Clock,
  CheckCircle2,
  FileText,
  Shield,
  Loader,
  AlertCircle,
  Bot,
  TrendingUp,
  BarChart3,
  Sparkles,
  AlertTriangle,
} from "lucide-react";
import { claimsAPI, ClaimRiskDetails, ApiError } from "@/lib/api";
import { cn } from "@/lib/utils";

// ---------------------------------------------------------------------------
// Pipeline stage definitions
// ---------------------------------------------------------------------------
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

// Human-readable labels used in the pipeline display and AI text
const STAGE_LABELS: Record<string, string> = {
  stage_1_validation: "Input Validation",
  stage_2_internal_verify: "Internal Verification",
  stage_3_registry_verify: "Registry Verified",
  stage_4_risk_identify: "Risk Identification",
  stage_5_risk_scoring: "Risk Scoring",
  stage_6_ai_fraud: "AI Fraud Detection",
  stage_7_decision_engine: "Decision Engine",
  stage_8_decision_outcome: "Decision Outcome",
  stage_9_audit: "Audit Logging",
};

const buildStages = (processingLogs: any[]): Stage[] => {
  const logMap = new Map<string, string>();
  for (const log of processingLogs) {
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

// ---------------------------------------------------------------------------
// Utility: snake_case → Title Case
// ---------------------------------------------------------------------------
function snakeToTitle(str: string): string {
  return str
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

// ---------------------------------------------------------------------------
// Utility: risk level from score
// ---------------------------------------------------------------------------
function getRiskLevel(score: number): { label: string; color: string } {
  if (score < 25) return { label: "Safe", color: "text-green-600" };
  if (score < 50) return { label: "Low Risk", color: "text-yellow-600" };
  if (score < 75) return { label: "High Risk", color: "text-orange-600" };
  return { label: "Critical", color: "text-red-600" };
}

// ---------------------------------------------------------------------------
// Score bar
// ---------------------------------------------------------------------------
function ScoreBar({
  label,
  score,
  weight,
}: {
  label: string;
  score: number;
  weight?: string;
}) {
  const pct = Math.min(100, Math.max(0, score));
  const barColor =
    pct < 25
      ? "bg-green-500"
      : pct < 50
      ? "bg-yellow-500"
      : "bg-red-500";
  const { label: riskLabel, color: riskColor } = getRiskLevel(pct);

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-sm">
        <span className="text-muted-foreground">
          {label}
          {weight && (
            <span className="ml-1 text-xs opacity-60">({weight})</span>
          )}
        </span>
        <div className="flex items-center gap-2">
          <span className="font-semibold">{score}/100</span>
          <span className={cn("text-xs font-medium", riskColor)}>
            {riskLabel}
          </span>
        </div>
      </div>
      <div className="h-2 w-full rounded-full bg-muted overflow-hidden">
        <div
          className={cn("h-full rounded-full transition-all", barColor)}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Decision Analysis Card
// ---------------------------------------------------------------------------
function DecisionAnalysisCard({ riskDetails }: { riskDetails: ClaimRiskDetails }) {
  const scores = riskDetails.risk_scores as any | null;

  // Extract numeric scores defensively
  const ruleScore: number = scores?.rule_based_score ?? 0;
  const aiScore: number = scores?.ai_fraud_score ?? 0;
  const combinedScore: number = scores?.combined_score ?? 0;
  const riskLevel = getRiskLevel(combinedScore);

  const indicators: any[] = riskDetails.risk_indicators ?? [];

  // Passed checks from processing logs
  const passedStageKeys = (riskDetails.processing_logs ?? [])
    .filter((l: any) => l.status === "success")
    .map((l: any) => l.stage as string);

  return (
    <div className="bg-card rounded-xl border border-border shadow-gov-card p-6 mb-6">
      <h2 className="text-lg font-semibold mb-5 flex items-center gap-2">
        <BarChart3 className="h-5 w-5 text-primary" />
        Decision Analysis
      </h2>

      {/* Score Overview */}
      <div className="space-y-3 mb-6">
        <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
          Score Overview
        </h3>
        <ScoreBar label="Rule-Based Score" score={ruleScore} weight="60%" />
        <ScoreBar label="AI Fraud Score" score={aiScore} weight="40%" />
        <ScoreBar label="Combined Score" score={combinedScore} />
        <div className="flex items-center gap-2 pt-1">
          <span className="text-xs text-muted-foreground">Overall Risk Level:</span>
          <span
            className={cn(
              "text-xs font-semibold px-2 py-0.5 rounded-full",
              combinedScore < 25 && "bg-green-100 text-green-700",
              combinedScore >= 25 && combinedScore < 50 && "bg-yellow-100 text-yellow-700",
              combinedScore >= 50 && combinedScore < 75 && "bg-orange-100 text-orange-700",
              combinedScore >= 75 && "bg-red-100 text-red-700"
            )}
          >
            {riskLevel.label}
          </span>
        </div>
      </div>

      {/* Risk Factors */}
      <div className="mb-6">
        <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-3">
          Risk Factors Detected
        </h3>
        {indicators.length === 0 ? (
          <div className="flex items-center gap-2 text-sm text-green-600">
            <CheckCircle2 className="h-4 w-4" />
            No risk factors detected
          </div>
        ) : (
          <div className="space-y-2">
            {indicators.map((ind: any, idx: number) => {
              const severity: string = ind.severity ?? "low";
              const severityClasses: Record<string, string> = {
                low: "bg-blue-100 text-blue-700",
                medium: "bg-amber-100 text-amber-700",
                high: "bg-red-100 text-red-700",
              };
              const badgeClass =
                severityClasses[severity.toLowerCase()] ?? "bg-gray-100 text-gray-700";

              const weight: number = ind.weight ?? 0;
              const contribution =
                combinedScore > 0
                  ? Math.round((weight / combinedScore) * 100)
                  : 0;

              return (
                <div
                  key={idx}
                  className="flex items-start gap-3 rounded-lg border border-border p-3 text-sm"
                >
                  <span
                    className={cn(
                      "mt-0.5 rounded px-1.5 py-0.5 text-xs font-semibold flex-shrink-0",
                      badgeClass
                    )}
                  >
                    {severity.charAt(0).toUpperCase() + severity.slice(1)}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium">
                      {snakeToTitle(ind.indicator_type ?? ind.type ?? "Unknown")}
                    </p>
                    {ind.description && (
                      <p className="text-muted-foreground text-xs mt-0.5">
                        {ind.description}
                      </p>
                    )}
                  </div>
                  <span className="text-xs text-muted-foreground flex-shrink-0">
                    +{weight} pts ({contribution}%)
                  </span>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Passed Checks */}
      {passedStageKeys.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide mb-3">
            Passed Checks
          </h3>
          <div className="flex flex-wrap gap-2">
            {passedStageKeys.map((key: string) => (
              <div
                key={key}
                className="flex items-center gap-1.5 rounded-md bg-green-50 border border-green-200 px-2 py-1 text-xs text-green-700"
              >
                <CheckCircle2 className="h-3 w-3" />
                {STAGE_LABELS[key] ?? snakeToTitle(key)}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// AI Assessment paragraph generator
// ---------------------------------------------------------------------------
const INDICATOR_EXPLANATIONS: Record<string, string> = {
  alive_in_registry:
    "the deceased is still recorded as alive in the civil registry — the death has not been officially registered",
  major_identity_mismatch:
    "there is a major discrepancy between the name on the claim and the name in official records",
  minor_identity_mismatch:
    "there is a minor name discrepancy between the claim and official records (possible spelling variation)",
  duplicate_claim:
    "a claim for this deceased person has already been submitted — only one claim per deceased is permitted",
  timing_anomaly:
    "the claim was submitted unusually soon after the reported date of death, which is a common fraud indicator",
  claimant_history_flag:
    "this claimant has a history of previous suspicious or rejected claims",
  contribution_insufficient:
    "the deceased did not meet the minimum contribution period required to qualify for benefits",
  not_eligible:
    "the claimant could not be verified as a registered spouse or child of the deceased in the civil registry",
  registry_not_found:
    "the deceased could not be found in the civil registry database",
  relationship_suspicious:
    "the stated relationship between the claimant and deceased could not be confirmed",
  geographic_anomaly:
    "the claim was submitted from an unusually distant location relative to the deceased's registered address",
  multiple_device_claims:
    "multiple claims were submitted from different devices in a short time period",
  rapid_succession_claims:
    "this claimant submitted multiple claims in rapid succession, which is unusual behaviour",
  cross_reference_mismatch:
    "information on this claim conflicts with data found in other related records",
};

function generateAIText(
  decision: string,
  riskDetails: ClaimRiskDetails
): string {
  const scores = riskDetails.risk_scores as any | null;
  const combinedScore: number = scores?.combined_score ?? 0;
  const ruleScore: number = scores?.rule_based_score ?? 0;
  const aiScore: number = scores?.ai_fraud_score ?? 0;
  const riskLevel = getRiskLevel(combinedScore);
  const indicators: any[] = riskDetails.risk_indicators ?? [];
  const upper = decision.toUpperCase();

  let text = "";

  // Opening sentence
  if (upper === "APPROVED") {
    text += `This claim was approved after passing all 9 verification stages. `;
  } else if (upper === "REJECTED") {
    text += `This claim was rejected following a comprehensive 9-stage automated review. `;
  } else if (upper === "FLAGGED") {
    text += `This claim has been flagged for manual investigator review. `;
  } else {
    text += `This claim completed the 9-stage automated review pipeline. `;
  }

  // Score sentence
  text += `The combined risk score of ${combinedScore.toFixed(1)}/100 (${riskLevel.label}) `;
  if (upper === "APPROVED") {
    text += `is well within the approval threshold of 25/100. `;
  } else if (upper === "REJECTED") {
    text += `exceeded the rejection threshold of 51/100. `;
  } else {
    text += `falls in the manual-review range (26–50/100). `;
  }

  // Indicator explanations
  if (indicators.length > 0) {
    const topIndicators = [...indicators]
      .sort((a, b) => (b.weight ?? 0) - (a.weight ?? 0))
      .slice(0, 4);

    const explanations = topIndicators.map((ind: any) => {
      const key: string = ind.indicator_type ?? ind.type ?? "";
      const explanation = INDICATOR_EXPLANATIONS[key];
      const label = snakeToTitle(key);
      return explanation ? `${label} (${explanation})` : label;
    });

    if (upper === "REJECTED" || upper === "FLAGGED") {
      text += `The following issues were identified: ${explanations.join("; ")}. `;
    } else {
      text += `Minor concerns noted: ${explanations.join("; ")}. `;
    }
  } else {
    text += `No risk indicators were detected. `;
    if (upper === "APPROVED") {
      text += `The deceased's identity was confirmed in the civil registry and the claimant's eligibility as a registered beneficiary was verified. `;
    }
  }

  // Score breakdown
  text += `Scores: rule-based analysis (60% weight) = ${ruleScore.toFixed(1)}/100; AI fraud detection (40% weight) = ${aiScore.toFixed(1)}/100. `;

  // Closing recommendation
  if (upper === "APPROVED") {
    text += `Benefits should be processed in accordance with standard procedures.`;
  } else if (upper === "REJECTED") {
    text += `The claimant should ensure the deceased is registered as deceased in the civil registry, that their relationship (spouse or child) is recorded in the deceased's civil registry record, and that no prior claim exists before resubmitting.`;
  } else if (upper === "FLAGGED") {
    text += `An investigator will examine the flagged concerns and verify the supporting documentation before issuing a final decision.`;
  } else {
    text += `Please contact support for further assistance.`;
  }

  return text;
}

// ---------------------------------------------------------------------------
// AI Assessment Card
// ---------------------------------------------------------------------------
function AIAssessmentCard({
  decision,
  riskDetails,
}: {
  decision: string;
  riskDetails: ClaimRiskDetails;
}) {
  const paragraph = generateAIText(decision, riskDetails);
  const upper = decision.toUpperCase();

  const headerColor =
    upper === "APPROVED"
      ? "text-green-700"
      : upper === "REJECTED"
      ? "text-red-700"
      : upper === "FLAGGED"
      ? "text-amber-700"
      : "text-primary";

  return (
    <div className="bg-card rounded-xl border border-border shadow-gov-card p-6 mb-6">
      <h2 className={cn("text-lg font-semibold mb-4 flex items-center gap-2", headerColor)}>
        <Bot className="h-5 w-5" />
        AI Assessment
        <Sparkles className="h-4 w-4 opacity-60" />
      </h2>
      <p className="text-sm leading-relaxed text-muted-foreground">{paragraph}</p>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Main page
// ---------------------------------------------------------------------------
const ClaimDetails = () => {
  const { claimId } = useParams();
  const [claim, setClaim] = useState<any>(null);
  const [riskDetails, setRiskDetails] = useState<ClaimRiskDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    const fetchClaim = async () => {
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
          setError("Failed to fetch claim details");
          setLoading(false);
          return;
        }

        if (riskData.status === "fulfilled") {
          setRiskDetails(riskData.value);
        }
      } catch (err) {
        const apiError = err as ApiError | Error;
        const message =
          apiError instanceof Error
            ? apiError.message
            : (apiError as ApiError).message || "Failed to fetch claim";
        setError(message);
      } finally {
        setLoading(false);
      }
    };

    fetchClaim();
  }, [claimId]);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  };

  const downloadReport = () => {
    if (!claim) return;

    const scores = riskDetails?.risk_scores as any;
    const indicators: any[] = riskDetails?.risk_indicators ?? [];
    const logs: any[] = riskDetails?.processing_logs ?? [];
    const aiText = riskDetails ? generateAIText(claim.final_decision ?? claim.status, riskDetails) : "";

    const indicatorRows = indicators.map((ind: any) => `
      <tr>
        <td>${snakeToTitle(ind.indicator_type ?? "")}</td>
        <td>${ind.severity ?? "-"}</td>
        <td>${ind.description ?? "-"}</td>
        <td>+${ind.weight ?? 0} pts</td>
      </tr>`).join("");

    const stageRows = logs.map((log: any) => `
      <tr>
        <td>${snakeToTitle(log.stage ?? "")}</td>
        <td style="color:${log.status === "success" ? "green" : log.status === "failure" ? "red" : "orange"}">${log.status ?? "-"}</td>
        <td>${log.action ?? "-"}</td>
      </tr>`).join("");

    const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>Claim Report — ${claim.claim_number}</title>
  <style>
    body { font-family: Arial, sans-serif; font-size: 13px; color: #111; margin: 40px; }
    h1 { font-size: 20px; margin-bottom: 4px; }
    h2 { font-size: 15px; margin: 24px 0 8px; border-bottom: 1px solid #ddd; padding-bottom: 4px; }
    .badge { display:inline-block; padding: 2px 10px; border-radius: 12px; font-size:11px; font-weight:600; text-transform:uppercase; }
    .approved { background:#dcfce7; color:#166534; }
    .rejected { background:#fee2e2; color:#991b1b; }
    .flagged  { background:#fef3c7; color:#92400e; }
    .pending  { background:#e0e7ff; color:#3730a3; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; }
    th { text-align:left; background:#f3f4f6; padding:6px 8px; font-size:11px; text-transform:uppercase; }
    td { padding: 6px 8px; border-bottom: 1px solid #f0f0f0; }
    .grid { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
    .field { margin-bottom: 8px; }
    .label { font-size:11px; color:#888; text-transform:uppercase; }
    .value { font-weight:600; }
    .score-row { display:flex; justify-content:space-between; margin-bottom:6px; }
    .ai-box { background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:14px; margin-top:8px; line-height:1.7; }
    .footer { margin-top:40px; font-size:11px; color:#aaa; border-top:1px solid #eee; padding-top:10px; }
  </style>
</head>
<body>
  <h1>Claim Report</h1>
  <p style="color:#666">Generated: ${new Date().toLocaleString()}</p>

  <h2>Claim Overview</h2>
  <div class="grid">
    <div>
      <div class="field"><div class="label">Claim Number</div><div class="value">${claim.claim_number}</div></div>
      <div class="field"><div class="label">Status</div><div class="value"><span class="badge ${claim.status?.toLowerCase()}">${claim.status}</span></div></div>
      <div class="field"><div class="label">Decision</div><div class="value">${claim.final_decision ?? "Pending"}</div></div>
      <div class="field"><div class="label">Submitted</div><div class="value">${formatDate(claim.submission_date)}</div></div>
    </div>
    <div>
      <div class="field"><div class="label">Deceased National ID</div><div class="value">${claim.deceased_national_id}</div></div>
      <div class="field"><div class="label">Claimant</div><div class="value">${claim.claimant_name}</div></div>
    </div>
  </div>

  ${claim.decision_reason ? `
  <h2>Decision Reason</h2>
  <p>${claim.decision_reason}</p>` : ""}

  ${scores ? `
  <h2>Risk Scores</h2>
  <div class="score-row"><span>Rule-Based Score (60% weight)</span><strong>${(scores.rule_based_score ?? 0).toFixed(1)} / 100</strong></div>
  <div class="score-row"><span>AI Fraud Score (40% weight)</span><strong>${(scores.ai_fraud_score ?? 0).toFixed(1)} / 100</strong></div>
  <div class="score-row"><span>Combined Score</span><strong>${(scores.combined_score ?? 0).toFixed(1)} / 100</strong></div>
  <div class="score-row"><span>Risk Level</span><strong>${scores.risk_level ?? "-"}</strong></div>` : ""}

  ${indicators.length > 0 ? `
  <h2>Risk Indicators (${indicators.length})</h2>
  <table>
    <thead><tr><th>Indicator</th><th>Severity</th><th>Description</th><th>Score</th></tr></thead>
    <tbody>${indicatorRows}</tbody>
  </table>` : `<h2>Risk Indicators</h2><p>No risk indicators detected.</p>`}

  ${logs.length > 0 ? `
  <h2>Processing Pipeline</h2>
  <table>
    <thead><tr><th>Stage</th><th>Status</th><th>Action</th></tr></thead>
    <tbody>${stageRows}</tbody>
  </table>` : ""}

  ${aiText ? `
  <h2>AI Assessment</h2>
  <div class="ai-box">${aiText}</div>` : ""}

  <div class="footer">
    SSDB — Social Security Database &nbsp;|&nbsp; ${claim.claim_number} &nbsp;|&nbsp; Confidential
  </div>
</body>
</html>`;

    const blob = new Blob([html], { type: "text/html" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `claim-report-${claim.claim_number}.html`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col bg-muted/30">
        <Header />
        <main className="flex-1 py-8 flex items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <Loader className="h-8 w-8 animate-spin text-primary" />
            <p className="text-muted-foreground">Loading claim details...</p>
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
          <div className="container max-w-4xl">
            <Button variant="ghost" asChild className="mb-6">
              <Link to="/dashboard">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Dashboard
              </Link>
            </Button>
            <div className="p-6 rounded-lg bg-destructive/10 border border-destructive/30 flex items-start gap-4">
              <AlertCircle className="h-6 w-6 text-destructive flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-destructive mb-1">
                  Error Loading Claim
                </h3>
                <p className="text-sm text-destructive/80">{error}</p>
              </div>
            </div>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col bg-muted/30">
      <Header />

      <main className="flex-1 py-8">
        <div className="container max-w-4xl">
          {/* Back Link */}
          <Button variant="ghost" asChild className="mb-6">
            <Link to="/dashboard">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Link>
          </Button>

          {/* Claim Header */}
          <div className="bg-card rounded-xl border border-border shadow-gov-card p-6 mb-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
              <div>
                <div className="flex items-center gap-3 mb-1">
                  <h1 className="text-2xl font-bold">
                    {claim.claim_number || claim.claim_id}
                  </h1>
                  <StatusBadge status={claim.status as ClaimStatus} size="lg" />
                </div>
                <p className="text-muted-foreground">
                  Submitted {formatDate(claim.submission_date)}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <Button variant="outline" size="sm" onClick={downloadReport}>
                  <FileText className="h-4 w-4 mr-2" />
                  Download Report
                </Button>
              </div>
            </div>

            {/* Claim Info Grid */}
            <div className="grid md:grid-cols-2 gap-6">
              <div className="space-y-4">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
                  Deceased Information
                </h3>
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <User className="h-4 w-4 text-muted-foreground" />
                    <div>
                      <p className="text-xs text-muted-foreground">Full Name</p>
                      <p className="font-medium">Deceased Person</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <IdCard className="h-4 w-4 text-muted-foreground" />
                    <div>
                      <p className="text-xs text-muted-foreground">National ID</p>
                      <p className="font-medium">{claim.deceased_national_id}</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="space-y-4">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wide">
                  Claimant Information
                </h3>
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <Users className="h-4 w-4 text-muted-foreground" />
                    <div>
                      <p className="text-xs text-muted-foreground">Claimant</p>
                      <p className="font-medium">{claim.claimant_name}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Decision Info */}
          {claim.final_decision && (
            <div className="bg-card rounded-xl border border-success/20 shadow-gov-card p-6 mb-6 border-secure">
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2 text-success">
                <CheckCircle2 className="h-5 w-5" />
                Claim{" "}
                {claim.final_decision.charAt(0).toUpperCase() +
                  claim.final_decision.slice(1).toLowerCase()}
              </h2>
              {claim.decision_reason && (
                <p className="text-sm text-muted-foreground">
                  {claim.decision_reason}
                </p>
              )}
            </div>
          )}

          {/* Pipeline Progress */}
          {riskDetails &&
            riskDetails.processing_logs.length > 0 &&
            (() => {
              const stages = buildStages(riskDetails.processing_logs);
              const currentStage = stages.filter(
                (s) => s.status === "complete"
              ).length;
              return (
                <div className="bg-card rounded-xl border border-border shadow-gov-card p-6 mb-6">
                  <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                    <Shield className="h-5 w-5 text-primary" />
                    Processing Pipeline
                  </h2>
                  <StageIndicator
                    stages={stages}
                    currentStage={currentStage}
                    orientation="horizontal"
                    compact
                  />
                </div>
              );
            })()}

          {/* Decision Breakdown Card — NEW */}
          {riskDetails && (
            <DecisionAnalysisCard riskDetails={riskDetails} />
          )}

          {/* AI Recommendation Card — NEW */}
          {riskDetails && claim.final_decision && (
            <AIAssessmentCard
              decision={claim.final_decision}
              riskDetails={riskDetails}
            />
          )}

          {/* Claim Summary */}
          <div className="bg-card rounded-xl border border-border shadow-gov-card p-6">
            <h2 className="text-lg font-semibold mb-6 flex items-center gap-2">
              <Clock className="h-5 w-5 text-primary" />
              Claim Summary
            </h2>
            <div className="space-y-3">
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted-foreground">Claim Number</span>
                <span className="font-medium">{claim.claim_number}</span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted-foreground">Status</span>
                <StatusBadge status={claim.status as ClaimStatus} size="sm" />
              </div>
              {claim.final_decision && (
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Decision</span>
                  <span className="font-medium capitalize">
                    {claim.final_decision}
                  </span>
                </div>
              )}
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted-foreground">Submitted</span>
                <span className="font-medium">
                  {formatDate(claim.submission_date)}
                </span>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default ClaimDetails;
