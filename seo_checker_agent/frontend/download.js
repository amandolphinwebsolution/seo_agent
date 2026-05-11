document.getElementById("downloadBtn").addEventListener("click", () => {
  // Open PDF in new tab
  const pdfWindow = window.open("/reports/seo_report.pdf", "_blank");

  // If popup blocked, show message
  if (!pdfWindow) {
    showNotification("Please allow popups to download the PDF report", "warning");
    return;
  }

  // Show success message
  showNotification("PDF report opened in new tab", "success");
});

function showNotification(message, type = "info") {
  const notification = document.createElement("div");
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 15px 20px;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    z-index: 1000;
    max-width: 400px;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
  `;

  const colors = {
    success: { bg: "#d1fae5", text: "#065f46", icon: "fas fa-check-circle" },
    warning: { bg: "#fef3c7", text: "#d97706", icon: "fas fa-exclamation-triangle" },
    error: { bg: "#fee2e2", text: "#dc2626", icon: "fas fa-times-circle" },
    info: { bg: "#dbeafe", text: "#2563eb", icon: "fas fa-info-circle" }
  };

  const color = colors[type] || colors.info;
  notification.style.background = color.bg;
  notification.style.color = color.text;

  notification.innerHTML = `
    <i class="${color.icon}"></i>
    ${message}
  `;

  document.body.appendChild(notification);

  // Auto remove after 5 seconds
  setTimeout(() => {
    notification.style.animation = "slideOut 0.3s ease-out";
    setTimeout(() => notification.remove(), 300);
  }, 5000);
}

// Add slideOut animation
const style = document.createElement("style");
style.textContent = `
  @keyframes slideOut {
    from { transform: translateX(0); opacity: 1; }
    to { transform: translateX(100%); opacity: 0; }
  }
`;
document.head.appendChild(style);
