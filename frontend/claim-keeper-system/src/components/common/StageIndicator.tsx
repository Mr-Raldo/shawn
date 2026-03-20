import { Check, AlertCircle, Clock, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

export interface Stage {
  id: number;
  name: string;
  status: "pending" | "active" | "complete" | "error";
  description?: string;
}

interface StageIndicatorProps {
  stages: Stage[];
  currentStage: number;
  orientation?: "horizontal" | "vertical";
  showLabels?: boolean;
  compact?: boolean;
}

const StageIndicator = ({
  stages,
  currentStage,
  orientation = "horizontal",
  showLabels = true,
  compact = false,
}: StageIndicatorProps) => {
  const getStageIcon = (stage: Stage) => {
    switch (stage.status) {
      case "complete":
        return <Check className="h-4 w-4" />;
      case "active":
        return <Loader2 className="h-4 w-4 animate-spin" />;
      case "error":
        return <AlertCircle className="h-4 w-4" />;
      default:
        return <Clock className="h-4 w-4" />;
    }
  };

  const getStageStyles = (stage: Stage) => {
    switch (stage.status) {
      case "complete":
        return "bg-success text-success-foreground";
      case "active":
        return "bg-primary text-primary-foreground";
      case "error":
        return "bg-destructive text-destructive-foreground";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const getConnectorStyles = (stageIndex: number) => {
    const nextStage = stages[stageIndex + 1];
    if (!nextStage) return "";
    
    if (stages[stageIndex].status === "complete") {
      return "bg-success";
    }
    return "bg-muted";
  };

  if (orientation === "vertical") {
    return (
      <div className="flex flex-col gap-0">
        {stages.map((stage, index) => (
          <div key={stage.id} className="flex gap-3">
            <div className="flex flex-col items-center">
              <div
                className={cn(
                  "flex items-center justify-center rounded-full transition-colors",
                  compact ? "h-6 w-6" : "h-8 w-8",
                  getStageStyles(stage)
                )}
              >
                {compact ? (
                  <span className="text-xs font-semibold">{stage.id}</span>
                ) : (
                  getStageIcon(stage)
                )}
              </div>
              {index < stages.length - 1 && (
                <div
                  className={cn(
                    "w-0.5 flex-1 min-h-[24px]",
                    getConnectorStyles(index)
                  )}
                />
              )}
            </div>
            {showLabels && (
              <div className={cn("pb-6", index === stages.length - 1 && "pb-0")}>
                <p className="text-sm font-medium text-foreground">
                  Stage {stage.id}: {stage.name}
                </p>
                {stage.description && (
                  <p className="text-xs text-muted-foreground mt-0.5">
                    {stage.description}
                  </p>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="flex items-center w-full">
      {stages.map((stage, index) => (
        <div
          key={stage.id}
          className={cn("flex items-center", index < stages.length - 1 && "flex-1")}
        >
          <div className="flex flex-col items-center gap-1">
            <div
              className={cn(
                "flex items-center justify-center rounded-full transition-colors",
                compact ? "h-6 w-6" : "h-8 w-8",
                getStageStyles(stage)
              )}
            >
              {compact ? (
                <span className="text-xs font-semibold">{stage.id}</span>
              ) : (
                getStageIcon(stage)
              )}
            </div>
            {showLabels && (
              <p className="text-xs text-muted-foreground text-center max-w-[80px]">
                {stage.name}
              </p>
            )}
          </div>
          {index < stages.length - 1 && (
            <div className={cn("h-0.5 flex-1 mx-2", getConnectorStyles(index))} />
          )}
        </div>
      ))}
    </div>
  );
};

export default StageIndicator;
