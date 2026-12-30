const BADGE_TONES = {
  neutral: "border-border bg-surface-inset text-text-muted",
  accent: "border-accent/30 bg-accent-soft text-accent",
  solid: "border-accent bg-accent text-on-accent",
  success: "border-success/30 bg-success-soft text-success",
  warning: "border-warning/30 bg-warning-soft text-warning",
};

const BADGE_SIZES = {
  sm: "gap-1 px-2.5 py-0.5",
  md: "gap-1.5 px-3 py-1",
};

export default function Badge({ tone = "neutral", size = "sm", className = "", ...rest }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border text-xs font-semibold ${BADGE_SIZES[size]} ${BADGE_TONES[tone]} ${className}`.trim()}
      {...rest}
    />
  );
}
