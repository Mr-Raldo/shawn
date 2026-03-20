import { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Bot,
  Zap,
  X,
  CheckCircle2,
  XCircle,
  Loader,
  ChevronRight,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { claimsAPI, ApiError } from "@/lib/api";
import { useAuth } from "@/contexts/AuthContext";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

type StageStatus = "pending" | "processing" | "success" | "error";

interface PipelineStage {
  key: string;
  label: string;
  status: StageStatus;
  statusText?: string;
}

const STAGES: Omit<PipelineStage, "status" | "statusText">[] = [
  { key: "stage_1_validation", label: "Input Validation" },
  { key: "stage_2_internal_verify", label: "Internal Verification" },
  { key: "stage_3_registry_verify", label: "Registry Check" },
  { key: "stage_4_risk_identify", label: "Risk Identification" },
  { key: "stage_5_risk_scoring", label: "Risk Scoring" },
  { key: "stage_6_ai_fraud", label: "AI Fraud Detection" },
  { key: "stage_7_decision_engine", label: "Decision Engine" },
  { key: "stage_8_decision_outcome", label: "Decision Outcome" },
  { key: "stage_9_audit", label: "Audit Logging" },
];

type ProcessState = "idle" | "simulating" | "resolving" | "done" | "error";

// ---------------------------------------------------------------------------
// Helper: initial stages (all pending)
// ---------------------------------------------------------------------------
function buildInitialStages(): PipelineStage[] {
  return STAGES.map((s) => ({ ...s, status: "pending" as StageStatus }));
}

// ---------------------------------------------------------------------------
// Stage Dot
// ---------------------------------------------------------------------------
function StageDot({ status }: { status: StageStatus }) {
  if (status === "pending") {
    return <span className="h-3 w-3 rounded-full bg-gray-300 flex-shrink-0" />;
  }
  if (status === "processing") {
    return (
      <Loader className="h-3 w-3 text-blue-500 animate-spin flex-shrink-0" />
    );
  }
  if (status === "success") {
    return <CheckCircle2 className="h-3 w-3 text-green-500 flex-shrink-0" />;
  }
  // error
  return <XCircle className="h-3 w-3 text-red-500 flex-shrink-0" />;
}

// ---------------------------------------------------------------------------
// Decision Card
// ---------------------------------------------------------------------------
function DecisionCard({
  decision,
  claimId,
}: {
  decision: string;
  claimId: string;
}) {
  const upper = decision.toUpperCase();

  const colorMap: Record<string, string> = {
    APPROVED: "bg-green-50 border-green-300 text-green-800",
    REJECTED: "bg-red-50 border-red-300 text-red-800",
    FLAGGED: "bg-amber-50 border-amber-300 text-amber-800",
  };

  const classes = colorMap[upper] ?? "bg-gray-50 border-gray-300 text-gray-800";

  return (
    <div className={cn("mt-4 rounded-lg border p-3", classes)}>
      <p className="text-sm font-semibold tracking-wide">
        {upper === "APPROVED" && "Claim Approved"}
        {upper === "REJECTED" && "Claim Rejected"}
        {upper === "FLAGGED" && "Claim Flagged for Review"}
        {!["APPROVED", "REJECTED", "FLAGGED"].includes(upper) && `Decision: ${decision}`}
      </p>
      <Link
        to={`/claim/${claimId}`}
        className="mt-1 inline-flex items-center gap-1 text-xs underline underline-offset-2 opacity-80 hover:opacity-100"
      >
        View Full Details
        <ChevronRight className="h-3 w-3" />
      </Link>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Main component
// ---------------------------------------------------------------------------
export default function ClaimChat() {
  const { user } = useAuth();

  // Panel open/close
  const [open, setOpen] = useState(false);

  // Form fields
  const [deceasedId, setDeceasedId] = useState("");
  const [claimantId, setClaimantId] = useState("");
  const [claimantName, setClaimantName] = useState(user?.full_name ?? "");
  const [relationship, setRelationship] = useState<"spouse" | "child" | "">("");

  // Pipeline / process state
  const [processState, setProcessState] = useState<ProcessState>("idle");
  const [stages, setStages] = useState<PipelineStage[]>(buildInitialStages());
  const [errorMessage, setErrorMessage] = useState("");
  const [resultClaimId, setResultClaimId] = useState("");
  const [finalDecision, setFinalDecision] = useState("");

  // Timer ref for the simulation interval
  const simulationRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const simulatingIndexRef = useRef<number>(0);

  // Sync claimant name if auth user changes (e.g. late load)
  useEffect(() => {
    if (user?.full_name && !claimantName) {
      setClaimantName(user.full_name);
    }
  }, [user]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (simulationRef.current) clearInterval(simulationRef.current);
    };
  }, []);

  // ---------------------------------------------------------------------------
  // Reset
  // ---------------------------------------------------------------------------
  const resetForm = () => {
    setDeceasedId("");
    setClaimantId("");
    setClaimantName(user?.full_name ?? "");
    setRelationship("");
    setProcessState("idle");
    setStages(buildInitialStages());
    setErrorMessage("");
    setResultClaimId("");
    setFinalDecision("");
    if (simulationRef.current) clearInterval(simulationRef.current);
    simulatingIndexRef.current = 0;
  };

  // ---------------------------------------------------------------------------
  // Stop simulation interval
  // ---------------------------------------------------------------------------
  const stopSimulation = () => {
    if (simulationRef.current) {
      clearInterval(simulationRef.current);
      simulationRef.current = null;
    }
  };

  // ---------------------------------------------------------------------------
  // Animate final resolution from log data
  // ---------------------------------------------------------------------------
  const animateResolution = (
    processingLogs: Array<{ stage: string; status: string }>,
    decision: string,
    claimId: string
  ) => {
    const logMap = new Map<string, string>();
    for (const log of processingLogs) {
      logMap.set(log.stage, log.status);
    }

    // Snapshot the current stages at the moment API resolved
    setStages((prev) => {
      // Mark all stages that were still "processing" or "pending" as we go
      return prev.map((s) => ({ ...s, status: s.status === "processing" ? "pending" : s.status }));
    });

    let idx = 0;
    const interval = setInterval(() => {
      if (idx >= STAGES.length) {
        clearInterval(interval);
        setFinalDecision(decision);
        setResultClaimId(claimId);
        setProcessState("done");
        return;
      }

      const stageKey = STAGES[idx].key;
      const logStatus = logMap.get(stageKey);
      let newStatus: StageStatus = "success";
      if (logStatus === "failure") newStatus = "error";
      else if (!logStatus) newStatus = "pending"; // stage not reached

      setStages((prev) =>
        prev.map((s, i) =>
          i === idx ? { ...s, status: newStatus } : s
        )
      );

      idx++;
    }, 400);
  };

  // ---------------------------------------------------------------------------
  // Submit handler
  // ---------------------------------------------------------------------------
  const handleSubmit = async () => {
    if (!deceasedId || !claimantId || !claimantName || !relationship) return;

    // Set up initial state — all pending, first one processing
    const initialStages = buildInitialStages();
    initialStages[0].status = "processing";
    setStages(initialStages);
    setProcessState("simulating");
    setErrorMessage("");
    simulatingIndexRef.current = 0;

    // Start the simulation ticker (800ms per stage)
    let simIdx = 0;
    simulationRef.current = setInterval(() => {
      simIdx++;
      if (simIdx >= STAGES.length) {
        // Hit the ceiling — keep last stage spinning until API responds
        stopSimulation();
        return;
      }
      simulatingIndexRef.current = simIdx;
      setStages((prev) =>
        prev.map((s, i) => {
          if (i < simIdx) return { ...s, status: "success" };
          if (i === simIdx) return { ...s, status: "processing" };
          return s;
        })
      );
    }, 800);

    // Meanwhile call the API
    try {
      const response = await claimsAPI.submitClaim({
        deceased_national_id: deceasedId,
        claimant_national_id: claimantId,
        claimant_name: claimantName,
        claimant_relationship: relationship,
      });

      stopSimulation();
      setProcessState("resolving");

      // Fetch risk details to get processing_logs
      try {
        const riskDetails = await claimsAPI.getClaimRiskDetails(response.claim_id);
        animateResolution(
          riskDetails.processing_logs,
          response.status ?? "unknown",
          response.claim_id
        );
      } catch {
        // Fall back: just mark all as success and show decision
        setStages(STAGES.map((s) => ({ ...s, status: "success" })));
        setFinalDecision(response.status ?? "processed");
        setResultClaimId(response.claim_id);
        setProcessState("done");
      }
    } catch (err) {
      stopSimulation();
      const apiErr = err as ApiError | Error;
      const msg =
        "message" in apiErr ? apiErr.message : "An unexpected error occurred.";
      setErrorMessage(msg);
      setProcessState("error");
      // Mark current processing stage as error
      setStages((prev) =>
        prev.map((s) =>
          s.status === "processing" ? { ...s, status: "error" } : s
        )
      );
    }
  };

  const isProcessing = processState === "simulating" || processState === "resolving";
  const formDisabled = isProcessing || processState === "done";

  // ---------------------------------------------------------------------------
  // Render
  // ---------------------------------------------------------------------------
  return (
    <>
      {/* Floating trigger button */}
      {!open && (
        <button
          onClick={() => setOpen(true)}
          className="fixed bottom-6 right-6 z-50 flex items-center gap-2 rounded-full bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-lg hover:bg-primary/90 transition-colors"
        >
          <Zap className="h-4 w-4" />
          Quick Claim
        </button>
      )}

      {/* Backdrop (mobile) */}
      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/30 md:hidden"
          onClick={() => setOpen(false)}
        />
      )}

      {/* Side panel */}
      {open && (
        <div className="fixed right-0 top-0 z-50 flex h-full w-[380px] max-w-full flex-col bg-background shadow-2xl border-l border-border">
          {/* Header */}
          <div className="flex items-center justify-between border-b border-border px-4 py-3">
            <div className="flex items-center gap-2">
              <Bot className="h-5 w-5 text-primary" />
              <span className="font-semibold text-sm">AI Claim Assistant</span>
            </div>
            <button
              onClick={() => setOpen(false)}
              className="rounded-md p-1 hover:bg-muted transition-colors"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* Scrollable body */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {/* Form */}
            <div className="space-y-3">
              <div className="space-y-1">
                <Label htmlFor="cc-deceased-id" className="text-xs">
                  Deceased National ID
                </Label>
                <Input
                  id="cc-deceased-id"
                  value={deceasedId}
                  onChange={(e) => setDeceasedId(e.target.value)}
                  placeholder="e.g. ZW-1234567"
                  disabled={formDisabled}
                  className="h-8 text-sm"
                />
              </div>

              <div className="space-y-1">
                <Label htmlFor="cc-claimant-id" className="text-xs">
                  Your National ID
                </Label>
                <Input
                  id="cc-claimant-id"
                  value={claimantId}
                  onChange={(e) => setClaimantId(e.target.value)}
                  placeholder="e.g. ZW-7654321"
                  disabled={formDisabled}
                  className="h-8 text-sm"
                />
              </div>

              <div className="space-y-1">
                <Label htmlFor="cc-claimant-name" className="text-xs">
                  Your Full Name
                </Label>
                <Input
                  id="cc-claimant-name"
                  value={claimantName}
                  onChange={(e) => setClaimantName(e.target.value)}
                  placeholder="Full name"
                  disabled={formDisabled}
                  className="h-8 text-sm"
                />
              </div>

              <div className="space-y-1">
                <Label htmlFor="cc-relationship" className="text-xs">
                  Relationship
                </Label>
                <Select
                  value={relationship}
                  onValueChange={(v) => setRelationship(v as "spouse" | "child")}
                  disabled={formDisabled}
                >
                  <SelectTrigger id="cc-relationship" className="h-8 text-sm">
                    <SelectValue placeholder="Select relationship" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="spouse">Spouse</SelectItem>
                    <SelectItem value="child">Child</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {processState === "idle" || processState === "error" ? (
                <Button
                  className="w-full h-8 text-sm"
                  onClick={processState === "error" ? resetForm : handleSubmit}
                  disabled={
                    processState === "idle" &&
                    (!deceasedId || !claimantId || !claimantName || !relationship)
                  }
                >
                  {processState === "error" ? "Retry" : "Process Claim"}
                </Button>
              ) : null}

              {isProcessing && (
                <Button className="w-full h-8 text-sm" disabled>
                  <Loader className="h-3 w-3 mr-2 animate-spin" />
                  Processing...
                </Button>
              )}
            </div>

            {/* Error message */}
            {processState === "error" && errorMessage && (
              <div className="rounded-md bg-destructive/10 border border-destructive/30 p-3 text-xs text-destructive">
                {errorMessage}
              </div>
            )}

            {/* Pipeline stages — shown once processing begins */}
            {processState !== "idle" && (
              <div className="space-y-1">
                <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-2">
                  Processing Pipeline
                </p>
                {stages.map((stage) => (
                  <div
                    key={stage.key}
                    className="flex items-center gap-2 py-1"
                  >
                    <StageDot status={stage.status} />
                    <span
                      className={cn(
                        "text-xs flex-1",
                        stage.status === "success" && "text-green-700",
                        stage.status === "error" && "text-red-600",
                        stage.status === "processing" && "text-blue-600 font-medium",
                        stage.status === "pending" && "text-muted-foreground"
                      )}
                    >
                      {stage.label}
                    </span>
                    {stage.statusText && (
                      <span className="text-xs text-muted-foreground">
                        {stage.statusText}
                      </span>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Final decision card */}
            {processState === "done" && finalDecision && resultClaimId && (
              <DecisionCard decision={finalDecision} claimId={resultClaimId} />
            )}

            {/* Start over after completion */}
            {processState === "done" && (
              <Button
                variant="outline"
                className="w-full h-8 text-sm"
                onClick={resetForm}
              >
                Start New Claim
              </Button>
            )}
          </div>
        </div>
      )}
    </>
  );
}
