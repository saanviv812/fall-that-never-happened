import "@fontsource-variable/inter";
import "@fontsource-variable/source-serif-4";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import "./tokens.css";
import "./styles.css";

createRoot(document.getElementById("root")!).render(<App />);
