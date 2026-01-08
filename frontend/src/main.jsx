import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import App from "./App.jsx";
import { OpenApiProvider } from "./state/OpenApiContext.jsx";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      <OpenApiProvider>
        <App />
      </OpenApiProvider>
    </BrowserRouter>
  </React.StrictMode>
);
