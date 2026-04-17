import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Header: React.FC = () => {
  const location = useLocation();
  
  const isActive = (path: string) => 
    location.pathname === path ? 'text-blue-400' : 'text-gray-300 hover:text-white';

  return (
    <header className="bg-gray-800 border-b border-gray-700 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-8">
          <Link to="/" className="text-xl font-bold text-white">
            LocalScript
          </Link>
          <nav className="flex gap-6">
            <Link to="/" className={isActive('/')}>
              Dashboard
            </Link>
            <Link to="/chat" className={isActive('/chat')}>
              Chat
            </Link>
            <Link to="/settings" className={isActive('/settings')}>
              Settings
            </Link>
          </nav>
        </div>
        <div className="text-sm text-gray-400">
          Local AI Agent
        </div>
      </div>
    </header>
  );
};

export default Header;