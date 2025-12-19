document.addEventListener("DOMContentLoaded", function () {
  const toggle = document.getElementById("theme-toggle");
  const currentTheme = localStorage.getItem("theme") || "dark";

  // Apply saved theme
  document.documentElement.setAttribute("data-theme", currentTheme);

  // Update button label
  toggle.textContent = currentTheme === "dark" ? "☀️ Light" : "🌙 Dark";

  // Toggle theme
  toggle.addEventListener("click", () => {
    const theme = document.documentElement.getAttribute("data-theme");
    const newTheme = theme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", newTheme);
    localStorage.setItem("theme", newTheme);
    toggle.textContent = newTheme === "dark" ? "☀️ Light" : "🌙 Dark";
  });
});
