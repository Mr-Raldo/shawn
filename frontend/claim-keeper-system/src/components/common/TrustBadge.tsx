import { cn } from "@/lib/utils";
import { Shield, Lock, CheckCircle, Server } from "lucide-react";

type BadgeType = "secure" | "encrypted" | "verified" | "compliant";

interface TrustBadgeProps {
  type: BadgeType;
  size?: "sm" | "md";
}

const badgeConfig: Record<BadgeType, {
  label: string;
  icon: React.ReactNode;
  description: string;
}> = {
  secure: {
    label: "Secure",
    icon: <Shield className="h-4 w-4" />,
    description: "Government-grade security",
  },
  encrypted: {
    label: "Encrypted",
    icon: <Lock className="h-4 w-4" />,
    description: "End-to-end encryption",
  },
  verified: {
    label: "Verified",
    icon: <CheckCircle className="h-4 w-4" />,
    description: "Official verification",
  },
  compliant: {
    label: "Compliant",
    icon: <Server className="h-4 w-4" />,
    description: "Regulatory compliant",
  },
};

const TrustBadge = ({ type, size = "md" }: TrustBadgeProps) => {
  const config = badgeConfig[type];

  return (
    <div
      className={cn(
        "inline-flex items-center gap-2 rounded-lg border border-success/20 bg-success/5",
        size === "sm" ? "px-2 py-1" : "px-3 py-2"
      )}
    >
      <span className="text-success">{config.icon}</span>
      <div className="flex flex-col">
        <span className={cn("font-medium text-success", size === "sm" ? "text-xs" : "text-sm")}>
          {config.label}
        </span>
        {size === "md" && (
          <span className="text-xs text-muted-foreground">{config.description}</span>
        )}
      </div>
    </div>
  );
};

export default TrustBadge;
