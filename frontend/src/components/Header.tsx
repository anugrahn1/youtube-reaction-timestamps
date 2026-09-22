import { Link } from "react-router-dom";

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

                <a href="#">
                    GitHub ↗
                </a>
            </nav>
        </header>
    );
}

export default Header;
