import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { apiRequest } from "../api/client.js";

const OpenApiContext = createContext({
  loading: true,
  error: null,
  openapi: null,
  discovery: null,
});

function resolveRef(openapi, ref) {
  if (!ref || !ref.startsWith("#/")) {
    return null;
  }
  const parts = ref.replace("#/", "").split("/");
  let node = openapi;
  for (const part of parts) {
    node = node?.[part];
  }
  return node || null;
}

function resolveSchema(openapi, schema) {
  if (!schema) {
    return null;
  }
  if (schema.$ref) {
    return resolveRef(openapi, schema.$ref);
  }
  return schema;
}

function findPath(paths, parts, method) {
  const entries = Object.entries(paths || {});
  for (const [path, ops] of entries) {
    if (!parts.every((part) => path.includes(part))) {
      continue;
    }
    if (ops?.[method]) {
      return { path, operation: ops[method] };
    }
  }
  return null;
}

function extractRequestBody(openapi, operation) {
  const content = operation?.requestBody?.content || {};
  const jsonSchema = resolveSchema(openapi, content["application/json"]?.schema);
  const formSchema = resolveSchema(openapi, content["multipart/form-data"]?.schema);

  return {
    contentTypes: Object.keys(content),
    jsonSchema,
    formSchema,
  };
}

function detectFileField(formSchema) {
  const properties = formSchema?.properties || {};
  for (const [key, value] of Object.entries(properties)) {
    if (value?.format === "binary" || value?.format === "byte") {
      return key;
    }
  }
  return "file";
}

function buildDiscovery(openapi) {
  if (!openapi?.paths) {
    return null;
  }
  const nlpMatch = findPath(openapi.paths, ["/nlp", "/predict"], "post");
  const visionMatch = findPath(openapi.paths, ["/vision", "/predict"], "post");
  const recoMatch = findPath(openapi.paths, ["/reco", "/recommend"], "post");

  const nlp = nlpMatch
    ? {
        path: nlpMatch.path,
        method: "post",
        ...extractRequestBody(openapi, nlpMatch.operation),
      }
    : null;

  const vision = visionMatch
    ? {
        path: visionMatch.path,
        method: "post",
        ...extractRequestBody(openapi, visionMatch.operation),
      }
    : null;

  const reco = recoMatch
    ? {
        path: recoMatch.path,
        method: "post",
        ...extractRequestBody(openapi, recoMatch.operation),
      }
    : null;

  const visionFileField = detectFileField(vision?.formSchema);

  return {
    nlp,
    vision: vision ? { ...vision, fileField: visionFileField } : null,
    reco,
  };
}

export function OpenApiProvider({ children }) {
  const [openapi, setOpenapi] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;

    async function loadOpenApi() {
      setLoading(true);
      const response = await apiRequest("/openapi.json");
      if (!active) return;

      if (response.ok) {
        setOpenapi(response.data);
        setError(null);
      } else {
        setOpenapi(null);
        setError(response.error || { message: "Unable to load OpenAPI" });
      }
      setLoading(false);
    }

    loadOpenApi();

    return () => {
      active = false;
    };
  }, []);

  const discovery = useMemo(() => buildDiscovery(openapi), [openapi]);

  const value = useMemo(
    () => ({
      openapi,
      loading,
      error,
      discovery,
    }),
    [openapi, loading, error, discovery]
  );

  return <OpenApiContext.Provider value={value}>{children}</OpenApiContext.Provider>;
}

export function useOpenApi() {
  return useContext(OpenApiContext);
}
