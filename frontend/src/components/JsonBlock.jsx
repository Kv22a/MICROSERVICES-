import styles from "./JsonBlock.module.css";

export default function JsonBlock({ title, data }) {
  if (!data) {
    return null;
  }
  return (
    <section className={styles.block}>
      <div className={styles.title}>{title}</div>
      <pre className={styles.pre}>{JSON.stringify(data, null, 2)}</pre>
    </section>
  );
}
