import { Monitor, Moon, Sun } from "lucide-react";

import useThemeStore, { supportsThemeSwitch } from "../store/themeStore";

const OPTIONS = [
  { value: "system", label: "시스템", Icon: Monitor },
  { value: "light", label: "라이트", Icon: Sun },
  { value: "dark", label: "다크", Icon: Moon },
];

export default function ThemeSwitch({ showLabels = false }) {
  const choice = useThemeStore((state) => state.choice);
  const setChoice = useThemeStore((state) => state.setChoice);

  if (!supportsThemeSwitch) return null;

  return (
    <div
      role="group"
      aria-label="화면 테마"
      className="inline-flex items-center gap-0.5 rounded-lg border border-border bg-surface-inset p-0.5"
    >
      {OPTIONS.map((option) => {
        const { value, label } = option;
        const Icon = option.Icon;
        const selected = choice === value;
        return (
          <button
            key={value}
            type="button"
            aria-pressed={selected}
            aria-label={showLabels ? undefined : label}
            title={`${label} 테마`}
            onClick={() => setChoice(value)}
            className={`inline-flex items-center justify-center gap-1.5 rounded-md text-xs font-semibold transition-colors ${
              showLabels ? "px-3 py-1.5" : "h-7 w-7"
            } ${
              selected
                ? "bg-surface-raised text-text shadow-card ring-1 ring-border-strong"
                : "text-text-subtle hover:text-text"
            }`}
          >
            <Icon size={15} aria-hidden="true" />
            {showLabels && label}
          </button>
        );
      })}
    </div>
  );
}
