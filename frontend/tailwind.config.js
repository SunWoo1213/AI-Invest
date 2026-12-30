import typography from '@tailwindcss/typography';

const role = (name) => `color-mix(in srgb, var(--${name}) calc(<alpha-value> * 100%), transparent)`;

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: ['selector', '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        bg: role('bg'),
        surface: {
          DEFAULT: role('surface'),
          inset: role('surface-inset'),
          raised: role('surface-raised'),
          overlay: role('surface-overlay'),
        },
        text: {
          DEFAULT: role('text'),
          muted: role('text-muted'),
          subtle: role('text-subtle'),
        },
        link: role('link'),
        border: {
          DEFAULT: role('border'),
          strong: role('border-strong'),
        },
        focus: role('focus'),
        accent: {
          DEFAULT: role('accent'),
          hover: role('accent-hover'),
          soft: role('accent-soft'),
        },
        'on-accent': role('on-accent'),
        rise: role('rise'),
        fall: role('fall'),
        flat: role('flat'),
        success: {
          DEFAULT: role('success'),
          soft: role('success-soft'),
        },
        warning: {
          DEFAULT: role('warning'),
          soft: role('warning-soft'),
        },
        danger: {
          DEFAULT: role('danger'),
          soft: role('danger-soft'),
        },
        star: role('star'),
      },
    },
  },
  plugins: [
    typography,
  ],
}
