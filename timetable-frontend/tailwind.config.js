export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        primary: "#B22222",
        lightbg: "#E8E8C8",
        softgreen: "#B4CDA0",
        darkgreen: "#6E9E54",
        darkbg: "#0f0f0f",
        cardbg: "#1a1a1a",
      },

      keyframes: {
        float: {
          "0%": { transform: "translateY(0px) translateX(0px)" },
          "50%": { transform: "translateY(-25px) translateX(15px)" },
          "100%": { transform: "translateY(0px) translateX(0px)" },
        },
      },

      animation: {
        float: "float 6s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
