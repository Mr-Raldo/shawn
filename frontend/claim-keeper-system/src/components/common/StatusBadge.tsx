import { cn } from "@/lib/utils";
import { CheckCircle2, XCircle, Clock, AlertTriangle, HelpCircle } from "lucide-react";

export type ClaimStatus = "approved" | "rejected" | "pending" | "flagged" | "under_review";

interface StatusBadgeProps {
  status: ClaimStatus;
  size?: "sm" | "md" | "lg";
  showIcon?: boolean;
}

const statusConfig: Record<ClaimStatus, {
  label: string;
  className: string;
  icon: React.ReactNode;
}> = {
  approved: {
    label: "Approved",
    className: "bg-success/10 text-success border-success/20",
    icon: <CheckCircle2 className="h-3.5 w-3.5" />,
  },
  rejected: {
    label: "Rejected",
    className: "bg-destructive/10 text-destructive border-destructive/20",
    icon: <XCircle className="h-3.5 w-3.5" />,
  },
  pending: {
    label: "Pending",
    className: "bg-warning/10 text-warning border-warning/20",
    icon: <Clock className="h-3.5 w-3.5" />,
  },
  flagged: {
    label: "Flagged",
    className: "bg-info/10 text-info border-info/20",
    icon: <AlertTriangle className="h-3.5 w-3.5" />,
  },
  under_review: {
    label: "Under Review",
    className: "bg-muted text-muted-foreground border-muted-foreground/20",
    icon: <HelpCircle className="h-3.5 w-3.5" />,
  },
};

const sizeConfig = {
  sm: "px-2 py-0.5 text-xs",
  md: "px-2.5 py-1 text-sm",
  lg: "px-3 py-1.5 text-sm",
};

const StatusBadge = ({ status, size = "md", showIcon = true }: StatusBadgeProps) => {
  const config = statusConfig[status];

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full font-medium border",
        config.className,
        sizeConfig[size]
      )}
    >
      {showIcon && config.icon}
      {config.label}
    </span>
  );
};

export default StatusBadge;
