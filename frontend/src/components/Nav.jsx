import { NavLink } from "react-router-dom";
import styles from "./Nav.module.css";

const links = [
  { to: "/", label: "Home" },
  { to: "/nlp", label: "NLP Sentiment" },
  { to: "/vision", label: "Vision" },
  { to: "/recommendations", label: "Recommendations" },
  { to: "/health", label: "Health / Debug" },
];

export default function Nav() {
  return (
    <nav className={styles.nav}>
      {links.map((link) => (
        <NavLink
          key={link.to}
          to={link.to}
          className={({ isActive }) =>
            `${styles.link} ${isActive ? styles.active : ""}`
          }
        >
          {link.label}
        </NavLink>
      ))}
    </nav>
  );
}
