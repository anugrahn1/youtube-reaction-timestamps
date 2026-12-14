import { NavLink } from "react-router-dom";
import { LuMoon, LuSettings } from "react-icons/lu";
import { SiGithub } from "react-icons/si";

type HeaderProps = {
    darkMode: boolean;
    onToggleTheme: () => void;
    onOpenSettings?: () => void;
};

function Header({ darkMode, onToggleTheme, onOpenSettings }: HeaderProps) {
    return (
        <header className="header">
            <div className="header-inner">
                <NavLink className="logo" to="/" end>
                    <img src={`${import.meta.env.BASE_URL}favicon.svg`} width="22" height="22" alt="" />
                    Reaction Timestamps
                </NavLink>

                <div className="header-actions">
                    <nav className="nav" aria-label="Main navigation">
                        <NavLink to="/how-it-works">How it works</NavLink>
                        <a href="https://github.com/anugrahn1" target="_blank" rel="noopener noreferrer">
                            <SiGithub aria-hidden="true" />
                            GitHub
                        </a>
                    </nav>
                    <button
                        className="button button-secondary theme-toggle"
                        type="button"
                        aria-pressed={darkMode}
                        onClick={onToggleTheme}
                    >
                        <LuMoon aria-hidden="true" />
                        Dark mode
                    </button>
                    {onOpenSettings && (
                        <button
                            className="button button-secondary settings-trigger"
                            type="button"
                            aria-label="Settings"
                            title="Settings"
                            onClick={onOpenSettings}
                        >
                            <LuSettings aria-hidden="true" />
                            <span>Settings</span>
                        </button>
                    )}
                </div>
            </div>
        </header>
    );
}

export default Header;
