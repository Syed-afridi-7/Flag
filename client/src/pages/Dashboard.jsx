import { useState, useEffect } from 'react';
import axios from 'axios';
import MissionCard from '../components/MissionCard';
import CyberTerminal from '../components/CyberTerminal';

export default function Dashboard() {
  const [missions, setMissions] = useState([]);
  const [user, setUser] = useState(null);

  useEffect(() => {
    // In a real app, we would fetch from the API here using the JWT token
    // For this demonstration, we will use mock data that reflects the Node.js backend shape

    const mockUser = {
      username: localStorage.getItem('username') || 'Operative_X',
      level: 'Cyber Initiate',
      xp: 1250,
      completedMissions: ['m_01']
    };
    setUser(mockUser);

    const mockMissions = [
      {
        _id: 'm_01',
        title: 'Operation: Crimson Shadow',
        category: 'Web Exploitation',
        difficulty: 'Medium',
        baseXP: 250,
        isActive: true
      },
      {
        _id: 'm_02',
        title: 'Encrypted Payload Delivery',
        category: 'Cryptography',
        difficulty: 'High',
        baseXP: 500,
        isActive: true
      },
      {
        _id: 'm_03',
        title: 'Recon: Aegis Sec Gateway',
        category: 'OSINT',
        difficulty: 'Low',
        baseXP: 100,
        isActive: true
      }
    ];
    setMissions(mockMissions);
  }, []);

  if (!user) return <div className="text-white">Loading Systems...</div>;

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Top Status Bar */}
      <section className="bg-nexus-panel border border-gray-800 rounded-xl p-6 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white font-mono">Welcome back, <span className="text-nexus-green">{user.username}</span></h2>
          <p className="text-gray-400 font-mono text-sm mt-1">Current Clearance: {user.level}</p>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-400 font-mono mb-1">Total Experience</div>
          <div className="text-3xl font-bold font-mono text-nexus-purple">{user.xp.toLocaleString()}</div>
        </div>
      </section>

      {/* Terminal Section */}
      <section>
        <h3 className="text-lg font-mono text-white mb-4 flex items-center gap-2">
          <span className="w-2 h-2 bg-nexus-green rounded-full animate-pulse"></span>
          Active Terminal Interface
        </h3>
        <CyberTerminal />
      </section>

      {/* Missions Grid */}
      <section>
        <h3 className="text-lg font-mono text-white mb-4">Available Contracts</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {missions.map(mission => (
            <MissionCard 
              key={mission._id}
              title={mission.title}
              category={mission.category}
              difficulty={mission.difficulty}
              xp={mission.baseXP}
              isCompleted={user.completedMissions.includes(mission._id)}
            />
          ))}
        </div>
      </section>
    </div>
  );
}
