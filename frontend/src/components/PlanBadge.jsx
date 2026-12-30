import Badge from "./ui/Badge";

const BADGE_TONES = {
  FREE: "neutral",
  PLUS: "accent",
  PRO: "solid",
};

export default function PlanBadge({ tier = "FREE", isLoading = false }) {
  const label = isLoading ? "확인 중" : tier;

  return (
    <Badge tone={BADGE_TONES[tier] || BADGE_TONES.FREE}>
      {label}
    </Badge>
  );
}
