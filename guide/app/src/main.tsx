import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import "./styles.css";

const root = document.getElementById("root");
if (!root) throw new Error("guide: index.html has no #root element to render into; the build template is broken.");
createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
