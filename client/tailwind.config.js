/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        mono: ['Fira Code', 'monospace'],
      },
      colors: {
        nexus: {
          bg: '#0B0C10',
          panel: '#1F2833',
          green: '#4ADE80',
          red: '#F87171',
          purple: '#A855F7'
        }
      }
    },
  },
  plugins: [],
}
