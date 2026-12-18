import type { Config } from 'tailwindcss'

const config: Config = {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{vue,ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: [
          '-apple-system',
          'BlinkMacSystemFont',
          '"SF Pro Display"',
          '"SF Pro Text"',
          '"Inter"',
          'system-ui',
          'sans-serif',
        ],
      },
      colors: {
        brand: {
          50: '#faf5ff',
          100: '#f3e8ff',
          200: '#e9d5ff',
          300: '#d8b4fe',
          400: '#c084fc',
          500: '#a855f7',
          600: '#9333ea',
          700: '#7e22ce',
          800: '#6b21a8',
          900: '#3b0764',
          950: '#16082c',
        },
      },
      boxShadow: {
        glass:
          '0 10px 36px -8px rgba(88, 28, 135, 0.16), inset 0 1px 0 0 rgba(255, 255, 255, 0.8)',
        'glass-dark':
          '0 14px 40px -10px rgba(0, 0, 0, 0.55), inset 0 1px 0 0 rgba(233, 213, 255, 0.18)',
        'glass-sm':
          '0 4px 16px -4px rgba(88, 28, 135, 0.12), inset 0 1px 0 0 rgba(255, 255, 255, 0.72)',
      },
      borderRadius: {
        '2xl': '1.25rem',
        '3xl': '1.75rem',
      },
    },
  },
  plugins: [],
}

export default config
