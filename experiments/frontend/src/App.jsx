import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import {
  Send,
  Atom,
  Terminal,
  History,
  Layout,
  Sidebar as SidebarIcon,
  X,
  Plus,
  Settings,
  User,
  Zap
} from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs) {
  return twMerge(clsx(inputs));
}

const HabitArchitect = () => {
  const [messages, setMessages] = useState([
    { role: 'system', content: 'Hello. I am the Habit Architect. We don’t rise to the level of our goals; we fall to the level of our systems. What behavior shall we re-architect today?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState('connecting'); // 'connecting' | 'connected' | 'disconnected'
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Tactical Streaming State
  const [displayBuffer, setDisplayBuffer] = useState("");
  const [isTyping, setIsTyping] = useState(false);

  const socketRef = useRef(null);
  const messagesEndRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const typewriterTimeoutRef = useRef(null);
  const chunkBufferRef = useRef("");

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, displayBuffer]);

  // Ultra-Fast Tactical Streaming Logic
  useEffect(() => {
    let animationFrameId;

    const drainBuffer = () => {
      const bufferLen = chunkBufferRef.current.length;

      if (bufferLen > 0) {
        // Ultra-Aggressive Scaling:
        // Large backlog (>300): Sprint through (25+ chars/frame)
        // Backlog (>100): Fast trot (10 chars/frame)
        // Small backlog (<50): Normal sprint (4 chars/frame)
        // Tiny backlog: Typewriter (1-2 chars/frame)
        let charsToTake = 1;
        if (bufferLen > 300) charsToTake = Math.min(bufferLen, 40);
        else if (bufferLen > 100) charsToTake = 12;
        else if (bufferLen > 50) charsToTake = 6;
        else if (bufferLen > 20) charsToTake = 3;

        const chars = chunkBufferRef.current.slice(0, charsToTake);
        chunkBufferRef.current = chunkBufferRef.current.slice(charsToTake);

        setMessages(prev => {
          const lastMsg = prev[prev.length - 1];
          if (lastMsg && lastMsg.role === 'agent') {
            return [...prev.slice(0, -1), { ...lastMsg, content: lastMsg.content + chars }];
          } else {
            return [...prev, { role: 'agent', content: chars }];
          }
        });

        // Use requestAnimationFrame for maximum frequency (60-120fps)
        animationFrameId = requestAnimationFrame(drainBuffer);
      } else {
        if (!isTyping) {
          setLoading(false);
        } else {
          // Wait for more chunks from the network
          animationFrameId = requestAnimationFrame(drainBuffer);
        }
      }
    };

    if (isTyping || chunkBufferRef.current.length > 0) {
      animationFrameId = requestAnimationFrame(drainBuffer);
    }

    return () => {
      if (animationFrameId) cancelAnimationFrame(animationFrameId);
    };
  }, [isTyping]);

  const connectWebSocket = () => {
    setConnectionStatus('connecting');
    const socket = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);
    socketRef.current = socket;

    socket.onopen = () => setConnectionStatus('connected');

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'chunk') {
        setIsTyping(true);
        chunkBufferRef.current += data.content;
      } else if (data.type === 'done') {
        setIsTyping(false);
      } else if (data.type === 'error') {
        setMessages(prev => [...prev, { role: 'system', content: `Error: ${data.content}` }]);
        setIsTyping(false);
        setLoading(false);
      }
    };

    socket.onclose = () => {
      setConnectionStatus('disconnected');
      reconnectTimeoutRef.current = setTimeout(connectWebSocket, 3000);
    };

    socket.onerror = () => setConnectionStatus('disconnected');
  };

  useEffect(() => {
    connectWebSocket();
    return () => {
      if (socketRef.current) {
        socketRef.current.onclose = null; // Prevent reconnect on intentional unmount
        socketRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [sessionId]);

  const handleSendMessage = (e) => {
    e.preventDefault();
    if (!input.trim() || loading || connectionStatus !== 'connected') return;

    const userText = input.trim();
    setMessages(prev => [...prev, { role: 'user', content: userText }]);
    setInput('');
    setLoading(true);
    socketRef.current.send(JSON.stringify({ content: userText }));
  };

  return (
    <div className="flex h-screen w-screen bg-[#0d1117] text-[#f0f6fc] font-outfit overflow-hidden">
      {/* Background Decor */}
      <div className="fixed inset-0 pointer-events-none opacity-20 overflow-hidden">
        <div className="absolute top-[10%] left-[5%] w-[400px] h-[400px] bg-accent blur-[120px] rounded-full"></div>
        <div className="absolute bottom-[20%] right-[10%] w-[500px] h-[500px] bg-accent-dark blur-[150px] rounded-full"></div>
      </div>

      <Sidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        messages={messages}
      />

      <main className="flex-1 flex flex-col items-center justify-center p-2 sm:p-6 lg:p-8 z-10 transition-all duration-500 overflow-hidden">
        <div className="glass-panel w-full max-w-5xl h-full flex flex-col border border-glass-border shadow-2xl overflow-hidden bg-glass-bg backdrop-blur-3xl animate-in fade-in zoom-in duration-500">
          {/* Header */}
          <header className="px-5 sm:px-8 py-5 flex justify-between items-center border-b border-glass-border bg-black/30 backdrop-blur-md">
            <div className="flex items-center gap-5">
              <button
                onClick={() => setSidebarOpen(true)}
                className="p-2.5 hover:bg-white/10 rounded-xl transition-all text-[#8b949e] hover:text-white active:scale-95 shadow-lg"
              >
                <SidebarIcon size={22} strokeWidth={1.5} />
              </button>
              <div className="flex items-center gap-3">
                <div className="p-2.5 bg-accent/10 rounded-2xl shadow-inner border border-accent/20">
                  <Atom size={28} className="text-accent" />
                </div>
                <div>
                  <h1 className="text-xl font-black tracking-tight leading-tight">Habit Architect</h1>
                  <span className="text-[11px] text-accent font-black uppercase tracking-[0.2em] block leading-none opacity-80 mt-1">Atomic Intelligence</span>
                </div>
              </div>
            </div>

            <div className="hidden sm:flex items-center gap-4">
              <div className={cn(
                "flex items-center gap-2.5 px-4 py-2 rounded-2xl border transition-all duration-500 shadow-sm",
                connectionStatus === 'connected' ? "bg-[#238636]/10 border-[#238636]/30 text-[#238636]" :
                  connectionStatus === 'connecting' ? "bg-amber-500/10 border-amber-500/30 text-amber-500" :
                    "bg-red-500/10 border-red-500/30 text-red-500"
              )}>
                <span className={cn(
                  "w-2 h-2 rounded-full",
                  connectionStatus === 'connected' ? "bg-[#238636] animate-pulse" :
                    connectionStatus === 'connecting' ? "bg-amber-500 animate-bounce" :
                      "bg-red-500"
                )}></span>
                <span className="text-xs font-bold tracking-wider uppercase">
                  {connectionStatus === 'connected' ? "Online" :
                    connectionStatus === 'connecting' ? "Connecting" : "Offline"}
                </span>
              </div>
              <button className="p-2.5 hover:bg-white/10 rounded-xl transition-all hover:text-white text-[#8b949e]">
                <Settings size={20} strokeWidth={1.5} />
              </button>
            </div>
          </header>

          {/* Chat Messenger */}
          <div className="flex-1 overflow-y-auto px-4 sm:px-10 py-10 flex flex-col gap-10 scrollbar-hide">
            <AnimatePresence initial={false} mode="popLayout">
              {messages.map((msg, idx) => (
                <MessageBubble
                  key={`${sessionId}-${idx}`}
                  msg={msg}
                  isLatest={idx === messages.length - 1}
                  isStreaming={loading && msg.role === 'agent'}
                />
              ))}
            </AnimatePresence>

            {loading && !messages[messages.length - 1]?.content && (
              <motion.div
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                className="flex items-center gap-4 self-start pl-2"
              >
                <div className="w-10 h-10 rounded-2xl bg-white/5 border border-glass-border flex items-center justify-center shadow-lg">
                  <Zap size={18} className="text-accent animate-pulse" />
                </div>
                <div className="flex gap-2">
                  {[0, 1, 2].map((i) => (
                    <motion.span
                      key={i}
                      animate={{ scale: [1, 1.5, 1], opacity: [0.3, 1, 0.3] }}
                      transition={{ repeat: Infinity, duration: 1, delay: i * 0.2 }}
                      className="w-1.5 h-1.5 bg-accent rounded-full"
                    ></motion.span>
                  ))}
                </div>
              </motion.div>
            )}
            <div ref={messagesEndRef} className="h-8" />
          </div>

          {/* Prompt Entry */}
          <footer className="p-6 sm:p-10 bg-black/40 backdrop-blur-2xl border-t border-glass-border">
            <form onSubmit={handleSendMessage} className="max-w-4xl mx-auto flex gap-4 items-center">
              <div className="relative flex-1 group">
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage(e);
                    }
                  }}
                  placeholder="Architect a new behavior pattern..."
                  rows={1}
                  className="w-full bg-white/5 border border-glass-border rounded-2xl pl-6 pr-14 py-4.5 focus:outline-none focus:border-accent/50 focus:ring-4 focus:ring-accent/5 transition-all placeholder:text-[#484f58] text-[15px] resize-none leading-relaxed shadow-inner block"
                  style={{ height: 'auto', minHeight: '60px' }}
                />
                <div className="absolute right-5 top-1/2 -translate-y-1/2 pointer-events-none opacity-20 group-focus-within:opacity-100 transition-opacity">
                  <Terminal size={18} className="text-accent" />
                </div>
              </div>
              <button
                type="submit"
                disabled={loading || !input.trim() || connectionStatus !== 'connected'}
                className="bg-accent hover:bg-accent-dark disabled:grayscale disabled:opacity-30 transition-all text-[#0d1117] w-[60px] h-[60px] rounded-2xl flex items-center justify-center shadow-accent-glow active:scale-90 flex-shrink-0"
              >
                <Send size={24} strokeWidth={2.5} />
              </button>
            </form>
            <p className="text-center text-[10px] text-[#484f58] mt-5 uppercase tracking-[0.3em] font-black opacity-50">Atomic Feedback Loop Active</p>
          </footer>
        </div>
      </main>
    </div>
  );
};

const Sidebar = ({ isOpen, onClose, messages }) => {
  return (
    <AnimatePresence>
      {isOpen && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 cursor-pointer"
          />
          <motion.aside
            initial={{ x: '-100%' }}
            animate={{ x: 0 }}
            exit={{ x: '-100%' }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className="fixed inset-y-0 left-0 w-80 bg-[#0d1117] border-r border-glass-border z-[60] flex flex-col overflow-hidden"
          >
            <header className="p-6 border-b border-glass-border flex justify-between items-center">
              <div className="flex items-center gap-2">
                <History size={18} className="text-accent" />
                <h2 className="font-bold">Neural History</h2>
              </div>
              <button onClick={onClose} className="p-1 hover:bg-white/5 rounded-lg">
                <X size={20} className="text-[#8b949e]" />
              </button>
            </header>

            <div className="flex-1 overflow-y-auto p-4 space-y-2">
              <button className="w-full flex items-center justify-center gap-2 p-3 bg-white/5 border border-dashed border-glass-border rounded-xl hover:bg-white/10 transition-colors text-sm font-medium">
                <Plus size={16} />
                New Architecture
              </button>

              <div className="pt-4 space-y-1">
                <p className="px-3 text-[10px] uppercase tracking-wider text-[#484f58] font-bold mb-2">Recent Systems</p>
                <div className="px-3 py-2 bg-accent/10 border border-accent/20 rounded-xl cursor-default">
                  <div className="text-xs font-semibold truncate text-accent">Active Session: Habits</div>
                  <div className="text-[10px] text-[#8b949e] mt-0.5">Updated just now</div>
                </div>
              </div>
            </div>

            <footer className="p-4 border-t border-glass-border bg-black/20">
              <div className="flex items-center gap-3 p-2">
                <div className="w-8 h-8 rounded-full bg-accent/20 flex items-center justify-center">
                  <User size={16} className="text-accent" />
                </div>
                <div>
                  <div className="text-[11px] font-bold">Faisal Ahmed</div>
                  <div className="text-[9px] text-accent font-mono">ID: 0xHA-9201</div>
                </div>
              </div>
            </footer>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
};

const MessageBubble = ({ msg, isLatest, isStreaming }) => {
  const isAgent = msg.role === 'agent' || msg.role === 'system';
  const isSystem = msg.role === 'system';

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9, y: 30 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      layout
      className={cn(
        "flex w-full group transition-all duration-300",
        isAgent ? "justify-start" : "justify-end"
      )}
    >
      <div className={cn(
        "max-w-[90%] sm:max-w-[80%] lg:max-w-[70%] px-6 py-5 rounded-[2.5rem] relative transition-all duration-500",
        isAgent
          ? "bg-[#161b22]/80 border border-glass-border rounded-bl-none shadow-xl backdrop-blur-sm"
          : "bg-accent border border-accent/20 text-[#0d1117] font-semibold rounded-br-none shadow-accent-glow"
      )}>
        {isAgent && (
          <div className="absolute -left-14 top-1 hidden md:block opacity-0 group-hover:opacity-100 transition-all duration-300">
            <div className="w-11 h-11 rounded-2xl bg-[#0d1117] border border-glass-border flex items-center justify-center shadow-2xl">
              {isSystem ? <Layout size={20} className="text-[#8b949e]" /> : <Atom size={20} className="text-accent" />}
            </div>
          </div>
        )}

        <div className={cn(
          "prose prose-invert prose-sm max-w-none prose-p:leading-[1.8] prose-strong:text-white",
          !isAgent && "prose-p:text-[#0d1117] prose-strong:text-[#0d1117] prose-headings:text-[#0d1117]"
        )}>
          <ReactMarkdown>
            {msg.content}
          </ReactMarkdown>
          {isLatest && isStreaming && <span className="terminal-cursor !bg-white/40"></span>}
        </div>

        <div className={cn(
          "mt-3 text-[10px] font-black opacity-30 uppercase tracking-[0.1em] flex items-center gap-1.5",
          !isAgent && "text-[#0d1117] opacity-60"
        )}>
          {isAgent ? (isSystem ? 'KERNEL:STATUS' : 'SYSTEM:CORE_GEN') : 'USER:CMD_INIT'}
          <span className="w-1 h-1 rounded-full bg-current opacity-50"></span>
          {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </motion.div>
  );
};

export default HabitArchitect;
