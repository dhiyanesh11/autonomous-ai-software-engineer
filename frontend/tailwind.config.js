/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkBg: "#0D1117",
        sidebarBg: "#161B22",
        cardBg: "#1F2937",
        editorBg: "#1e1e1e",
      }
    },
  },
  plugins: [],
}
