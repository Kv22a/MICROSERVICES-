import { Routes, Route, Navigate } from "react-router-dom";

import Layout from "./components/Layout.jsx";
import Home from "./pages/Home.jsx";
import NLP from "./pages/NLP.jsx";
import Vision from "./pages/Vision.jsx";
import Recommendations from "./pages/Recommendations.jsx";
import Health from "./pages/Health.jsx";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/nlp" element={<NLP />} />
        <Route path="/vision" element={<Vision />} />
        <Route path="/recommendations" element={<Recommendations />} />
        <Route path="/health" element={<Health />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}
