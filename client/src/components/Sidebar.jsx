import { useState } from 'react';
import { motion } from 'framer-motion';
import { Terminal, Shield, Home, Trophy, LogOut } from 'lucide-react';

export default function Sidebar() {
  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  return (
    <div className="w-64 h-full bg-nexus-panel border-r border-gray-800 flex flex-col">
      <div className="p-6">
        <h1 className="text-2xl font-bold font-mono text-white flex items-center gap-2">
          <Shield className="text-nexus-green" />
          NEXUS
        </h1>
        <p className="text-xs text-gray-500 font-mono mt-1 tracking-widest">CYBER RANGE</p>
      </div>

      <nav className="flex-1 px-4 space-y-2 mt-4">
        <NavItem icon={<Home />} label="Dashboard" active />
        <NavItem icon={<Terminal />} label="Missions" />
        <NavItem icon={<Trophy />} label="Leaderboard" />
      </nav>

      <div className="p-4 border-t border-gray-800">
        <button onClick={handleLogout} className="flex items-center gap-2 text-gray-400 hover:text-nexus-red font-mono text-sm transition-colors w-full p-2 rounded hover:bg-white/5">
          <LogOut size={18} />
          <span>Disconnect</span>
        </button>
      </div>
    </div>
  );
}

function NavItem({ icon, label, active }) {
  return (
    <motion.button 
      whileHover={{ x: 4 }}
      className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg font-mono text-sm transition-colors
      ${active ? 'bg-nexus-green/10 text-nexus-green border border-nexus-green/20' : 'text-gray-400 hover:bg-white/5 hover:text-white'}`}
    >
      {icon}
      <span>{label}</span>
      {active && <span className="ml-auto w-2 h-2 rounded-full bg-nexus-green animate-pulse" />}
    </motion.button>
  );
}
