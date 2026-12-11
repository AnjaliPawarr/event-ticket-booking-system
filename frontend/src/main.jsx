import { createRoot } from "react-dom/client";
import AuthPage from "./AuthPage.jsx";
import "./index.css";

createRoot(document.getElementById("root")).render(<AuthPage onLogin={() => {}} />);
