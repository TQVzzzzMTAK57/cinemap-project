/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'cinema-dark': '#121214',
        'cinema-card': '#1a1a1e',
        'cinema-red': '#e50914',
      }
    },
  },
  plugins: [],
}