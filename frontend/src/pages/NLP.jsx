import { useState } from "react";

import { apiRequest } from "../api/client.js";
import { useOpenApi } from "../state/OpenApiContext.jsx";
import JsonBlock from "../components/JsonBlock.jsx";
import ui from "../styles/ui.module.css";

const SAMPLE_TEXT = "The deployment pipeline feels fast and reliable today.";

export default function NLP() {
  const { discovery } = useOpenApi();
  const endpoint = discovery?.nlp?.path || "/nlp/predict";
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [sending, setSending] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setSending(true);
    const response = await apiRequest(endpoint, {
      method: "POST",
      json: { text },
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

  return (
    <div className={ui.page}>
      <section className={ui.panel}>
        <h2 className={ui.heading}>NLP Sentiment</h2>
        <p className={ui.subheading}>
          Analyze sentiment for a text snippet via {endpoint}.
        </p>
        <form className={ui.form} onSubmit={handleSubmit}>
          <label className={ui.label} htmlFor="text">
            Input text
          </label>
          <textarea
            id="text"
            className={ui.textarea}
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="Share a sentence to analyze..."
          />
          <div className={ui.actions}>
            <button className={ui.button} type="submit" disabled={!text || sending}>
              {sending ? "Running..." : "Run sentiment"}
            </button>
            <button
              className={`${ui.button} ${ui.buttonSecondary}`}
              type="button"
              onClick={() => setText(SAMPLE_TEXT)}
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
