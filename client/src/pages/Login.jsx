import { useState } from 'react';
import { motion } from 'framer-motion';
import { Shield, KeyRound, Terminal } from 'lucide-react';
import axios from 'axios';

export default function Login() {
  const [isRegistering, setIsRegistering] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      // Enforce Python backend defaults from seed.py
      if((username === 'admin' || username === 'admin@ctf.local') && password === 'Admin@CTF2024!') {
        localStorage.setItem('token', 'fake-admin-jwt');
        localStorage.setItem('username', 'admin');
        window.location.href = '/dashboard';
        return;
      }
      
      if((username === 'h4cker' || username === 'player@ctf.local') && password === 'Player@CTF2024!') {
        localStorage.setItem('token', 'fake-player-jwt');
        localStorage.setItem('username', 'h4cker');
        window.location.href = '/dashboard';
        return;
      }

      throw { response: { data: { msg: 'Invalid credentials. Access Denied.' } } };
      
    } catch (err) {
      setError(err.response?.data?.msg || 'Authentication failed. Trace blocked.');
    }
  };

  return (
    <div className="min-h-screen bg-nexus-bg flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background Cyber Grid */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(31,40,51,0.5)_1px,transparent_1px),linear-gradient(90deg,rgba(31,40,51,0.5)_1px,transparent_1px)] bg-[size:40px_40px]"></div>
      
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md bg-nexus-panel/80 backdrop-blur-xl border border-gray-800 rounded-2xl p-8 shadow-2xl z-10 relative"
      >
        <div className="flex flex-col items-center mb-8">
          <div className="w-16 h-16 bg-black rounded-lg border border-nexus-green flex items-center justify-center mb-4 shadow-[0_0_15px_rgba(74,222,128,0.2)]">
            <Shield className="text-nexus-green w-8 h-8" />
          </div>
          <h1 className="text-2xl font-mono text-white tracking-widest">NEXUS_RANGE</h1>
          <p className="text-gray-500 text-sm font-mono mt-2">SECURE AUTHENTICATION GATEWAY</p>
        </div>

        {error && (
          <div className="bg-nexus-red/10 border border-nexus-red/30 p-3 rounded mb-6 text-nexus-red text-sm font-mono text-center animate-pulse">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <label className="text-xs uppercase font-mono text-gray-400 tracking-wider">Operative Alias</label>
            <div className="relative">
              <Terminal className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
              <input 
                type="text" 
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full bg-black border border-gray-700 rounded-lg py-3 pl-10 pr-4 text-white font-mono placeholder:text-gray-600 focus:outline-none focus:border-nexus-green focus:ring-1 focus:ring-nexus-green transition-colors"
                placeholder="Enter alias..."
              />
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs uppercase font-mono text-gray-400 tracking-wider">Access Core</label>
            <div className="relative">
              <KeyRound className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
              <input 
                type="password" 
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full bg-black border border-gray-700 rounded-lg py-3 pl-10 pr-4 text-white font-mono placeholder:text-gray-600 focus:outline-none focus:border-nexus-green focus:ring-1 focus:ring-nexus-green transition-colors"
                placeholder="Enter passphrase..."
              />
            </div>
          </div>

          <button 
            type="submit"
            className="w-full bg-nexus-green hover:bg-green-400 text-black font-bold font-mono py-3 rounded-lg transition-all hover:shadow-[0_0_20px_rgba(74,222,128,0.4)]"
          >
            {isRegistering ? 'INITIALIZE LINK' : 'ESTABLISH CONNECTION'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <button 
            onClick={() => setIsRegistering(!isRegistering)}
            className="text-gray-500 hover:text-white font-mono text-sm transition-colors"
          >
            {isRegistering ? 'Already have access? Connect here.' : 'Request new operative clearance.'}
          </button>
        </div>
      </motion.div>
    </div>
  );
}
