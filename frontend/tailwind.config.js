/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class', // supports explicit class toggles for light/dark theme
  theme: {
    extend: {
      colors: {
        noc: {
          bg: '#0F172A',         // Slate 900
          card: '#1E293B',       // Slate 800
          cardLight: '#334155',  // Slate 700
          border: '#334155',     // Slate 700
          primary: '#3B82F6',    // Blue 500
          secondary: '#8B5CF6',  // Violet 500
          success: '#10B981',    // Emerald 500
          warning: '#F59E0B',    // Amber 500
          danger: '#EF4444',     // Red 500
          muted: '#94A3B8',      // Slate 400
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      }
    },
  },
  plugins: [],
}
