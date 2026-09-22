import { Link } from "react-router-dom";
import { SiGithub } from "react-icons/si";

function Header() {
    return (
        <header className="header">
            <Link
                className="logo"
                to="/"
            >
                Reaction Timestamps
            </Link>

            <nav className="nav">
                <Link to="/how-it-works">
                    How it works
                </Link>

                <a
                    className="github-link"
                    href="https://github.com/anugrahn1"
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    <SiGithub size={15} />
                    <span>GitHub</span>
                </a>
            </nav>
        </header>
    );
}

export default Header;
