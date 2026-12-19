import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Landing from "./pages/Landing";
import Workspace from "./pages/Workspace";

export default function App() {
  return (
    <BrowserRouter>

      <Routes>

        {/* Landing page */}
        <Route path="/" element={<Landing />} />

        {/* Intelligence workspace */}
        <Route path="/workspace" element={<Workspace />} />

        {/* Redirect unknown URLs */}
        <Route path="*" element={<Navigate to="/" replace />} />

      </Routes>

    </BrowserRouter>
  );
}