/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          900: "#0f172a",
          800: "#172554", // Primary Navy
          700: "#1e3a8a",
        },
        brand: {
          blue: "#2563EB",  // Secondary Blue
          teal: "#0D9488",  // Accent Teal
          bg: "#F8FAFC",    // Background
          card: "#FFFFFF",  // Cards
          text: "#1E293B",  // Main Text
          muted: "#64748B", // Muted Text
          border: "#E2E8F0",// Borders
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
