/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#122B48",
          50: "#EEF3F8",
          100: "#D6E1EC",
          600: "#1B3D66",
          700: "#122B48",
          800: "#0D2036",
          900: "#081524",
        },
        teal: {
          DEFAULT: "#237A70",
          50: "#EDF7F5",
          100: "#D2ECE8",
          600: "#237A70",
          700: "#1B6159",
          800: "#144943",
        },
        surface: {
          DEFAULT: "#F3F6FA",
          card: "#FFFFFF",
          muted: "#E6ECF3",
        },
        accent: {
          DEFAULT: "#F1B84B",
          50: "#FEF8E8",
          100: "#FCECC2",
          600: "#C9911D",
          700: "#9A6D10",
        },
      },
      fontFamily: {
        sans: ['"Inter"', '"Noto Sans Tamil"', '"Noto Sans Devanagari"', "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 3px rgba(18, 43, 72, 0.06), 0 1px 2px rgba(18, 43, 72, 0.04)",
        elevated: "0 8px 24px rgba(18, 43, 72, 0.09)",
      },
      borderRadius: {
        xl: "0.875rem",
        "2xl": "1.125rem",
      },
    },
  },
  plugins: [],
};
