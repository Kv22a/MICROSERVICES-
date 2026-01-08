import Nav from "./Nav.jsx";
import styles from "./Layout.module.css";

export default function Layout({ children }) {
  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.brand}>
          <span className={styles.kicker}>Inference at Scale</span>
          <h1>AI Microservices Platform</h1>
        </div>
        <Nav />
      </header>
      <main className={styles.main}>{children}</main>
      <footer className={styles.footer}>
        <span>Gateway-powered UI - FastAPI microservices</span>
      </footer>
    </div>
  );
}
