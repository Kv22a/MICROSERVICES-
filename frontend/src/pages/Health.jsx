import { useState } from "react";

import { apiRequest, getApiBase } from "../api/client.js";
import JsonBlock from "../components/JsonBlock.jsx";
import ui from "../styles/ui.module.css";

export default function Health() {
  const [health, setHealth] = useState(null);
  const [ready, setReady] = useState(null);
  const [error, setError] = useState(null);

  async function fetchHealth() {
    const response = await apiRequest("/healthz");
    if (response.ok) {
      setHealth(response.data);
      setError(null);
    } else {
      setError(response.error);
    }
  }

  async function fetchReady() {
    const response = await apiRequest("/readyz");
    if (response.ok) {
      setReady(response.data);
      setError(null);
    } else {
      setError(response.error);
    }
  }

  async function handleSample() {
    const [healthResp, readyResp] = await Promise.all([
      apiRequest("/healthz"),
      apiRequest("/readyz"),
    ]);
    if (healthResp.ok) {
      setHealth(healthResp.data);
    }
    if (readyResp.ok) {
      setReady(readyResp.data);
    }
    if (!healthResp.ok || !readyResp.ok) {
      setError(healthResp.error || readyResp.error);
    } else {
      setError(null);
    }
  }

  return (
    <div className={ui.page}>
      <section className={ui.panel}>
        <h2 className={ui.heading}>Health & Debug</h2>
        <p className={ui.subheading}>
          Verify health endpoints and inspect metrics.
        </p>
        <div className={ui.actions}>
          <button className={ui.button} onClick={fetchHealth}>
            Check /healthz
          </button>
          <button className={`${ui.button} ${ui.buttonSecondary}`} onClick={fetchReady}>
            Check /readyz
          </button>
          <button className={`${ui.button} ${ui.buttonSecondary}`} onClick={handleSample}>
            Try sample request
          </button>
          <a className={`${ui.button} ${ui.buttonSecondary}`} href={`${getApiBase()}/metrics`}>
            Open /metrics
          </a>
        </div>
        {error ? (
          <div className={ui.error}>
            {error.message || "Request failed"} {error.code ? `(code ${error.code})` : ""}
          </div>
        ) : null}
        <JsonBlock title="/healthz" data={health} />
        <JsonBlock title="/readyz" data={ready} />
      </section>
    </div>
  );
}
