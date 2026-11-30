import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import AppErrorBoundary from "./components/AppErrorBoundary.jsx";
import "./styles/theme.css";
import "./styles/components.css";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error('Missing #root element. Check frontend/index.html.');
}

createRoot(rootElement).render(
  <React.StrictMode>
    <AppErrorBoundary>
      <App />
    </AppErrorBoundary>
  </React.StrictMode>
);
