/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'vercel-black': '#171717',
        'vercel-gray': {
          50: '#fafafa',
          100: '#ebebeb',
          400: '#808080',
          500: '#666666',
          600: '#4d4d4d',
          900: '#171717',
        },
        'ship-red': '#ff5b4f',
        'preview-pink': '#de1d8d',
        'develop-blue': '#0a72ef',
        'link-blue': '#0072f5',
        'focus-blue': 'hsla(212, 100%, 48%, 1)',
        'badge-blue': {
          bg: '#ebf5ff',
          text: '#0068d6',
        },
      },
      fontFamily: {
        sans: ['Geist', 'Arial', 'Apple Color Emoji', 'Segoe UI Emoji', 'Segoe UI Symbol', 'sans-serif'],
        mono: ['Geist Mono', 'ui-monospace', 'SFMono-Regular', 'Roboto Mono', 'Menlo', 'Monaco', 'Liberation Mono', 'DejaVu Sans Mono', 'Courier New', 'monospace'],
      },
      boxShadow: {
        'border': '0px 0px 0px 1px rgba(0,0,0,0.08)',
        'border-light': '0px 0px 0px 1px rgb(235,235,235)',
        'card': '0px 0px 0px 1px rgba(0,0,0,0.08), 0px 2px 2px rgba(0,0,0,0.04)',
        'card-full': '0px 0px 0px 1px rgba(0,0,0,0.08), 0px 2px 2px rgba(0,0,0,0.04), 0px 8px 8px -8px rgba(0,0,0,0.04), 0px 0px 0px 1px #fafafa',
      },
      letterSpacing: {
        'display': '-0.05em',
        'heading': '-0.03em',
        'card': '-0.02em',
        'semibold': '-0.01em',
      },
    },
  },
  plugins: [],
}
