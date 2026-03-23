import { BrowserRouter, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import Datasets from "./pages/Datasets";
import NewEvaluation from "./pages/NewEvaluation";
import Evaluations from "./pages/Evaluations";
import EvaluationResults from "./pages/EvaluationResults";
import Evaluators from "./pages/Evaluators";
import Settings from "./pages/Settings";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/datasets" element={<Datasets />} />
          <Route path="/evaluations/new" element={<NewEvaluation />} />
          <Route path="/evaluations/:id" element={<EvaluationResults />} />
          <Route path="/evaluations" element={<Evaluations />} />
          <Route path="/evaluators" element={<Evaluators />} />
          <Route path="/settings" element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
