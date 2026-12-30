const BUTTON_BASE =
  "inline-flex items-center justify-center gap-2 rounded-lg font-semibold transition-colors disabled:cursor-not-allowed";

const BUTTON_DISABLED = "disabled:border-border disabled:bg-surface-inset disabled:text-text-subtle";

const BUTTON_VARIANTS = {
  primary: `border border-transparent bg-accent text-on-accent hover:bg-accent-hover ${BUTTON_DISABLED}`,
  secondary: `border border-border bg-surface-raised text-text hover:border-border-strong ${BUTTON_DISABLED}`,
  ghost: "text-text-muted enabled:hover:bg-surface-raised enabled:hover:text-text disabled:text-text-subtle",
  danger: `border border-border bg-surface-raised text-text-muted hover:border-danger hover:text-danger ${BUTTON_DISABLED}`,
};

const BUTTON_SIZES = {
  sm: "px-3 py-1.5 text-xs",
  md: "px-4 py-2 text-sm",
  lg: "px-5 py-3 text-sm",
  icon: "h-10 w-10 shrink-0",
};

export const buttonClass = ({ variant = "primary", size = "md", className = "" } = {}) =>
  `${BUTTON_BASE} ${BUTTON_VARIANTS[variant]} ${BUTTON_SIZES[size]} ${className}`.trim();

const CARD_VARIANTS = {
  surface: "rounded-2xl border bg-surface shadow-card",
  inset: "rounded-xl border bg-surface-inset",
  overlay: "rounded-2xl border bg-surface-overlay shadow-overlay",
};

export const cardClass = ({ variant = "surface", borderClass = "border-border", className = "" } = {}) =>
  `${CARD_VARIANTS[variant]} ${borderClass} ${className}`.trim();

export const CARD_INTERACTIVE = "transition-colors hover:border-border-strong hover:bg-surface-raised";

const INPUT_SIZES = {
  sm: "px-3 py-2 text-xs",
  md: "px-3 py-2 text-sm",
};

const INPUT_FILLS = {
  surface: "bg-surface-inset",
  inset: "bg-surface",
};

export const inputClass = ({ size = "md", on = "surface", className = "" } = {}) =>
  `min-w-0 rounded-lg border border-border-strong text-text transition-colors placeholder:text-text-subtle disabled:cursor-not-allowed disabled:opacity-60 ${INPUT_FILLS[on]} ${INPUT_SIZES[size]} ${className}`.trim();

export const PAGE_TITLE = "text-2xl font-bold tracking-tight text-text sm:text-3xl";
export const SECTION_TITLE = "text-xl font-bold tracking-tight text-text";
export const CARD_TITLE = "text-lg font-bold text-text";
export const PAGE_STATUS = "py-20 text-center text-text-muted";
