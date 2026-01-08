import { useEffect, useMemo, useState } from "react";

import { apiRequest } from "../api/client.js";
import { useOpenApi } from "../state/OpenApiContext.jsx";
import JsonBlock from "../components/JsonBlock.jsx";
import ui from "../styles/ui.module.css";

const SAMPLE_PAYLOAD = {
  user_id: "user-123",
  history: ["item-1"],
  limit: 5,
};

function buildInitialState(schema) {
  const props = schema?.properties || {};
  const initial = {};
  Object.entries(props).forEach(([key, value]) => {
    if (value?.type === "array") {
      initial[key] = "";
    } else if (value?.type === "integer" || value?.type === "number") {
      initial[key] = value?.default ?? "";
    } else {
      initial[key] = value?.default ?? "";
    }
  });
  return initial;
}

function parseFormValues(schema, values) {
  const props = schema?.properties || {};
  const payload = {};
  Object.entries(props).forEach(([key, value]) => {
    const raw = values[key];
    if (raw === "" || raw === undefined) {
      return;
    }
    if (value?.type === "array") {
      payload[key] = String(raw)
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean);
      return;
    }
    if (value?.type === "integer") {
      payload[key] = Number.parseInt(raw, 10);
      return;
    }
    if (value?.type === "number") {
      payload[key] = Number(raw);
      return;
    }
    payload[key] = raw;
  });
  return payload;
}

export default function Recommendations() {
  const { discovery } = useOpenApi();
  const endpoint = discovery?.reco?.path || "/reco/recommend";
  const schema = discovery?.reco?.jsonSchema;
  const hasSchema = Boolean(schema?.properties);

  const [formValues, setFormValues] = useState(() => buildInitialState(schema));
  const [rawJson, setRawJson] = useState(JSON.stringify(SAMPLE_PAYLOAD, null, 2));
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [sending, setSending] = useState(false);

  const fields = useMemo(() => Object.entries(schema?.properties || {}), [schema]);

  useEffect(() => {
    if (schema?.properties) {
      setFormValues(buildInitialState(schema));
    }
  }, [schema]);

  function updateField(key, value) {
    setFormValues((prev) => ({ ...prev, [key]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSending(true);
    setError(null);

    let payload;
    if (hasSchema) {
      payload = parseFormValues(schema, formValues);
    } else {
      try {
        payload = JSON.parse(rawJson);
      } catch (err) {
        setError({ message: "Invalid JSON", code: 0 });
        setSending(false);
        return;
      }
    }

    const response = await apiRequest(endpoint, {
      method: "POST",
      json: payload,
    });

    setSending(false);
    if (response.ok) {
      setResult(response.data);
      setError(null);
    } else {
      setError(response.error);
      setResult(response.data);
    }
  }

  function handleSample() {
    if (hasSchema) {
      setFormValues({
        user_id: SAMPLE_PAYLOAD.user_id,
        history: SAMPLE_PAYLOAD.history.join(", "),
        limit: SAMPLE_PAYLOAD.limit,
      });
    } else {
      setRawJson(JSON.stringify(SAMPLE_PAYLOAD, null, 2));
    }
  }

  return (
    <div className={ui.page}>
      <section className={ui.panel}>
        <h2 className={ui.heading}>Recommendations</h2>
        <p className={ui.subheading}>
          Popularity-based recommendations with optional user history.
        </p>
        <form className={ui.form} onSubmit={handleSubmit}>
          {hasSchema ? (
            fields.map(([key, value]) => (
              <label className={ui.label} key={key}>
                {key}
                {value?.type === "array" ? (
                  <input
                    className={ui.input}
                    type="text"
                    value={formValues[key] || ""}
                    placeholder="comma separated"
                    onChange={(event) => updateField(key, event.target.value)}
                  />
                ) : (
                  <input
                    className={ui.input}
                    type={value?.type === "integer" || value?.type === "number" ? "number" : "text"}
                    value={formValues[key] || ""}
                    onChange={(event) => updateField(key, event.target.value)}
                  />
                )}
              </label>
            ))
          ) : (
            <label className={ui.label}>
              Raw JSON payload
              <textarea
                className={ui.textarea}
                value={rawJson}
                onChange={(event) => setRawJson(event.target.value)}
              />
            </label>
          )}
          <div className={ui.actions}>
            <button className={ui.button} type="submit" disabled={sending}>
              {sending ? "Running..." : "Get recommendations"}
            </button>
            <button
              className={`${ui.button} ${ui.buttonSecondary}`}
              type="button"
              onClick={handleSample}
            >
              Try sample request
            </button>
          </div>
        </form>
        {error ? (
          <div className={ui.error}>
            {error.message || "Request failed"} {error.code ? `(code ${error.code})` : ""}
          </div>
        ) : null}
        <JsonBlock title="Response" data={result} />
      </section>
    </div>
  );
}
