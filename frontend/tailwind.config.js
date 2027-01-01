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
        rise: {
          DEFAULT: role('rise'),
          soft: role('rise-soft'),
        },
        fall: {
          DEFAULT: role('fall'),
          soft: role('fall-soft'),
        },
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
      borderColor: {
        DEFAULT: 'var(--border)',
      },
      fontFamily: {
        sans: [
          '"Pretendard Variable"',
          'Pretendard',
          '-apple-system',
          'BlinkMacSystemFont',
          'system-ui',
          '"Apple SD Gothic Neo"',
          '"Noto Sans KR"',
          '"Malgun Gothic"',
          '"Segoe UI"',
          'Roboto',
          'sans-serif',
        ],
      },
      boxShadow: {
        card: '0 1px 2px var(--shadow-color)',
        overlay: '0 4px 12px var(--shadow-color), 0 16px 40px var(--shadow-color)',
      },
    },
  },
  plugins: [
    typography,
  ],
}
