import { useState, useRef, useEffect } from 'react';

const VIRTUAL_FS = {
  'systems': 'db01, web01, auth_server_9',
  'flag.txt': 'ERROR: Permission denied. Access level Alpha required.',
};

export default function CyberTerminal() {
  const [history, setHistory] = useState([
    'Nexus OS v2.0.1 initialized.', 
    'Secure connection established.',
    'Type "help" for a list of available commands.'
  ]);
  const [input, setInput] = useState('');
  const bottomRef = useRef(null);

  const executeCommand = (cmd) => {
    const rawArgs = cmd.trim().split(' ');
    const command = rawArgs[0].toLowerCase();
    
    let response = '';

    switch(command) {
      case 'whoami':
        response = 'nexus_operative';
        break;
      case 'nmap':
        if(rawArgs[1]) {
          response = `Starting Nmap...\nScanning target ${rawArgs[1]}\nDiscovered open port 22/tcp\nDiscovered open port 80/tcp (Aegis Sec Gateway)`;
        } else {
          response = 'nmap: missing target argument';
        }
        break;
      case 'cat':
        const file = rawArgs[1];
        if (file) {
          response = VIRTUAL_FS[file] || `cat: ${file}: No such file or directory`;
        } else {
          response = 'cat: missing file argument';
        }
        break;
      case 'ls':
        response = Object.keys(VIRTUAL_FS).join('  ');
        break;
      case 'help':
        response = 'Available commands: whoami, nmap, cat, ls, clear';
        break;
      case 'clear':
        setHistory([]);
        return;
      case '':
        return;
      default:
        response = `bash: ${command}: command not found`;
    }

    setHistory(prev => [...prev, `root@nexus:~# ${cmd}`, response]);
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      executeCommand(input);
    }
  };

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [history]);

  return (
    <div className="w-full h-80 bg-black border border-gray-800 rounded-lg p-4 font-mono text-sm overflow-auto text-nexus-green shadow-[0_0_15px_rgba(74,222,128,0.05)] relative">
      {history.map((line, i) => (
        <div key={i} className="whitespace-pre-wrap mb-1 opacity-90">{line}</div>
      ))}
      <div className="flex items-center mt-2">
        <span className="mr-2 text-nexus-green">root@nexus:~#</span>
        <input 
          type="text" 
          value={input} 
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          className="bg-transparent border-none outline-none text-nexus-green w-full focus:ring-0"
          spellCheck="false"
          autoComplete="off"
        />
      </div>
      <div ref={bottomRef} />
    </div>
  );
}
