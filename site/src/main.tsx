import "@fontsource-variable/figtree";
import "@fontsource-variable/source-serif-4";
import "@fontsource-variable/urbanist";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import "./tokens.css";
import "./styles.css";

createRoot(document.getElementById("root")!).render(<App />);
