import styles from "./EndpointHint.module.css";

export default function EndpointHint({ label, path, contentTypes }) {
  if (!path) {
    return null;
  }
  return (
    <div className={styles.hint}>
      <div className={styles.label}>{label}</div>
      <div className={styles.path}>{path}</div>
      {contentTypes?.length ? (
        <div className={styles.types}>{contentTypes.join(", ")}</div>
      ) : null}
    </div>
  );
}
