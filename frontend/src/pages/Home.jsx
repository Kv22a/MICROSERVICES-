import { useEffect, useState } from "react";

import { apiRequest } from "../api/client.js";
import { useOpenApi } from "../state/OpenApiContext.jsx";
import EndpointHint from "../components/EndpointHint.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import JsonBlock from "../components/JsonBlock.jsx";
import ui from "../styles/ui.module.css";

export default function Home() {
  const { loading, error, discovery } = useOpenApi();
  const [health, setHealth] = useState(null);
  const [ready, setReady] = useState(null);
  const [statusError, setStatusError] = useState(null);
  const [checking, setChecking] = useState(false);

  async function refreshStatus() {
    setChecking(true);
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
      setStatusError(healthResp.error || readyResp.error);
    } else {
      setStatusError(null);
    }
    setChecking(false);
  }

  useEffect(() => {
    refreshStatus();
  }, []);

  return (
    <div className={ui.page}>
      <section className={ui.panel}>
        <h2 className={ui.heading}>System status</h2>
        <p className={ui.subheading}>
          Live gateway health plus OpenAPI discovery for all microservices.
        </p>
        <div className={ui.actions}>
          <button className={ui.button} onClick={refreshStatus}>
            {checking ? "Checking..." : "Refresh status"}
          </button>
          <button
            className={`${ui.button} ${ui.buttonSecondary}`}
            onClick={refreshStatus}
          >
            Try sample request
          </button>
        </div>
        {statusError ? (
          <div className={ui.error}>{statusError.message}</div>
        ) : null}
        <div className={ui.gridTwo}>
          <div className={ui.panel}>
            <h3 className={ui.heading}>Gateway health</h3>
            <StatusBadge status={health?.status || "unknown"} />
            <JsonBlock title="/healthz" data={health} />
          </div>
          <div className={ui.panel}>
            <h3 className={ui.heading}>Gateway readiness</h3>
            <StatusBadge status={ready?.status || "unknown"} />
            <JsonBlock title="/readyz" data={ready} />
          </div>
        </div>
      </section>

      <section className={ui.panel}>
        <h2 className={ui.heading}>OpenAPI discovery</h2>
        <p className={ui.subheading}>
          {loading
            ? "Loading OpenAPI schema from gateway..."
            : "Resolved endpoints and request content types."}
        </p>
        {error ? <div className={ui.error}>{error.message}</div> : null}
        <div className={ui.gridTwo}>
          <EndpointHint
            label="NLP endpoint"
            path={discovery?.nlp?.path || "/nlp/predict"}
            contentTypes={discovery?.nlp?.contentTypes}
          />
          <EndpointHint
            label="Vision endpoint"
            path={discovery?.vision?.path || "/vision/predict"}
            contentTypes={discovery?.vision?.contentTypes}
          />
          <EndpointHint
            label="Recommendations"
            path={discovery?.reco?.path || "/reco/recommend"}
            contentTypes={discovery?.reco?.contentTypes}
          />
        </div>
      </section>
    </div>
  );
}
