import { motion } from 'framer-motion';

export default function MissionCard({ title, category, difficulty, isCompleted, xp }) {
  const getDifficultyColor = () => {
    switch(difficulty) {
      case 'Low': return 'text-blue-400 bg-blue-500/20';
      case 'Medium': return 'text-yellow-400 bg-yellow-500/20';
      case 'High': return 'text-red-400 bg-red-500/20';
      default: return 'text-gray-400 bg-gray-500/20';
    }
  };

  return (
    <motion.div 
      whileHover={{ scale: 1.02, y: -4 }}
      whileTap={{ scale: 0.98 }}
      className={`relative p-6 rounded-xl border backdrop-blur-md overflow-hidden cursor-pointer flex flex-col justify-between min-h-[160px]
        ${isCompleted ? 'border-nexus-green/30 bg-nexus-green/5' : 'border-gray-800 bg-nexus-panel/50'}`}
    >
      <div className="absolute top-0 right-0 p-4">
        <span className={`px-2 py-1 text-[10px] font-mono rounded ${getDifficultyColor()} uppercase tracking-wider`}>
          {difficulty}
        </span>
      </div>
      
      <div>
        <h3 className="text-lg font-bold text-white mb-1 font-mono tracking-tight">{title}</h3>
        <p className="text-xs text-gray-500 font-mono uppercase tracking-wider mb-4">{category}</p>
      </div>

      <div className="flex items-center gap-4 mt-auto font-mono text-sm text-gray-400">
        <div className="flex items-center gap-1.5">
          <span className={`w-2 h-2 rounded-full ${isCompleted ? 'bg-nexus-green' : 'bg-blue-500 animate-pulse'}`}></span>
          {isCompleted ? 'System Compromised' : 'Target Online'}
        </div>
        <div className="ml-auto">
          <span className="text-nexus-purple">+{xp}</span> XP
        </div>
      </div>
      
      {/* Decorative Grid */}
      <div className="absolute -z-10 inset-0 bg-[linear-gradient(rgba(255,255,255,0.01)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.01)_1px,transparent_1px)] bg-[size:20px_20px]"></div>
    </motion.div>
  );
}
