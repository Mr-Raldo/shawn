import { cn } from "@/lib/utils";
import { AlertTriangle, AlertCircle, CheckCircle, Shield } from "lucide-react";

export type RiskLevel = "low" | "medium" | "high" | "critical";

interface RiskIndicatorProps {
  level: RiskLevel;
  score?: number;
  showLabel?: boolean;
  size?: "sm" | "md" | "lg";
}

const riskConfig: Record<RiskLevel, {
  label: string;
  color: string;
  bgColor: string;
  icon: React.ReactNode;
}> = {
  low: {
    label: "Low Risk",
    color: "text-success",
    bgColor: "bg-success/10",
    icon: <CheckCircle className="h-4 w-4" />,
  },
  medium: {
    label: "Medium Risk",
    color: "text-warning",
    bgColor: "bg-warning/10",
    icon: <Shield className="h-4 w-4" />,
  },
  high: {
    label: "High Risk",
    color: "text-destructive",
    bgColor: "bg-destructive/10",
    icon: <AlertTriangle className="h-4 w-4" />,
  },
  critical: {
    label: "Critical Risk",
    color: "text-destructive",
    bgColor: "bg-destructive/20",
    icon: <AlertCircle className="h-4 w-4" />,
  },
};

const sizeConfig = {
  sm: { container: "gap-1.5", text: "text-xs", bar: "h-1" },
  md: { container: "gap-2", text: "text-sm", bar: "h-1.5" },
  lg: { container: "gap-2.5", text: "text-base", bar: "h-2" },
};

const RiskIndicator = ({ level, score, showLabel = true, size = "md" }: RiskIndicatorProps) => {
  const config = riskConfig[level];
  const sizing = sizeConfig[size];

  const getBarWidth = () => {
    if (score !== undefined) return `${Math.min(100, Math.max(0, score))}%`;
    switch (level) {
      case "low": return "25%";
      case "medium": return "50%";
      case "high": return "75%";
      case "critical": return "100%";
    }
  };

  const getBarColor = () => {
    switch (level) {
      case "low": return "bg-success";
      case "medium": return "bg-warning";
      case "high": return "bg-destructive";
      case "critical": return "bg-destructive";
    }
  };

  return (
    <div className={cn("flex flex-col", sizing.container)}>
      {showLabel && (
        <div className={cn("flex items-center gap-1.5", config.color)}>
          {config.icon}
          <span className={cn("font-medium", sizing.text)}>{config.label}</span>
          {score !== undefined && (
            <span className={cn("text-muted-foreground", sizing.text)}>
              ({score}%)
            </span>
          )}
        </div>
      )}
      <div className={cn("w-full rounded-full bg-muted", sizing.bar)}>
        <div
          className={cn("rounded-full transition-all duration-500", sizing.bar, getBarColor())}
          style={{ width: getBarWidth() }}
        />
      </div>
    </div>
  );
};

export default RiskIndicator;
