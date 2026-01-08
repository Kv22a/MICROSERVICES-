import styles from "./StatusBadge.module.css";

export default function StatusBadge({ status }) {
  const normalized = String(status || "unknown").toLowerCase();
  const tone = normalized.includes("ready") || normalized.includes("ok") ? "ok" : "warn";

  return (
    <span className={`${styles.badge} ${styles[tone]}`}>
      {normalized}
    </span>
  );
}
