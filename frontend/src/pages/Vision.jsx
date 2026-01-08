import { useMemo, useState } from "react";

import { apiRequest } from "../api/client.js";
import { useOpenApi } from "../state/OpenApiContext.jsx";
import JsonBlock from "../components/JsonBlock.jsx";
import ui from "../styles/ui.module.css";

const SAMPLE_BASE64 =
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg==";

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result;
      if (typeof result === "string") {
        const parts = result.split(",");
        resolve(parts.length > 1 ? parts[1] : result);
      } else {
        reject(new Error("Invalid file result"));
      }
    };
    reader.onerror = () => reject(reader.error || new Error("Unable to read file"));
    reader.readAsDataURL(file);
  });
}

export default function Vision() {
  const { discovery } = useOpenApi();
  const endpoint = discovery?.vision?.path || "/vision/predict";
  const [imageUrl, setImageUrl] = useState("");
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [sending, setSending] = useState(false);

  const mode = useMemo(() => {
    if (discovery?.vision?.contentTypes?.includes("multipart/form-data")) {
      return "multipart";
    }
    return "json";
  }, [discovery]);

  async function handleSubmit(event) {
    event.preventDefault();
    setSending(true);
    setError(null);

    if (!file && !imageUrl) {
      setError({ message: "Select a file or provide an image URL.", code: 0 });
      setSending(false);
      return;
    }

    let response;

    if (mode === "multipart") {
      const formData = new FormData();
      const field = discovery?.vision?.fileField || "file";
      if (file) {
        formData.append(field, file);
      }
      if (imageUrl) {
        formData.append("image_url", imageUrl);
      }
      response = await apiRequest(endpoint, { method: "POST", formData });
    } else {
      let payload = {};
      if (imageUrl) {
        payload = { image_url: imageUrl };
      } else if (file) {
        const base64 = await fileToBase64(file);
        payload = { image_base64: base64 };
      }
      response = await apiRequest(endpoint, { method: "POST", json: payload });
    }

    setSending(false);
    if (response.ok) {
      setResult(response.data);
      setError(null);
    } else {
      setError(response.error);
      setResult(response.data);
    }
  }

  async function handleSample() {
    setImageUrl("");
    setFile(null);
    setSending(true);
    const response = await apiRequest(endpoint, {
      method: "POST",
      json: { image_base64: SAMPLE_BASE64 },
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
        <h2 className={ui.heading}>Vision</h2>
        <p className={ui.subheading}>
          Upload an image file or provide a URL. Mode: {mode}.
        </p>
        <form className={ui.form} onSubmit={handleSubmit}>
          <label className={ui.label}>
            Image file
            <input
              className={ui.input}
              type="file"
              accept="image/*"
              onChange={(event) => setFile(event.target.files?.[0] || null)}
            />
          </label>
          <label className={ui.label}>
            Image URL (optional)
            <input
              className={ui.input}
              type="text"
              value={imageUrl}
              onChange={(event) => setImageUrl(event.target.value)}
              placeholder="https://example.com/image.jpg"
            />
          </label>
          <div className={ui.actions}>
            <button className={ui.button} type="submit" disabled={sending}>
              {sending ? "Running..." : "Run vision"}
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
