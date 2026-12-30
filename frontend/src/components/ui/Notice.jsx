const NOTICE_TONES = {
  neutral: "border-border bg-surface-inset text-text",
  plain: "border-border bg-surface text-text",
  warning: "border-warning/30 bg-warning-soft text-text",
  danger: "border-danger/30 bg-danger-soft text-text",
};

export default function Notice({ as = "div", tone = "neutral", className = "", ...rest }) {
  const Tag = as;
  return <Tag className={`rounded-xl border px-4 py-3 text-sm leading-6 ${NOTICE_TONES[tone]} ${className}`.trim()} {...rest} />;
}
