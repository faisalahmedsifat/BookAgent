import React, { useState, useEffect, useRef } from 'react';
import { Atom, Settings, MessageSquare, ArrowLeft } from 'lucide-react';
import ChatSidebar from './components/ChatSidebar';
import BookReader from './components/BookReader';
import Library from './components/Library';
import ReaderSettingsPanel from './components/ReaderSettingsPanel';

const App = () => {
  // Navigation State
  const [view, setView] = useState('library'); // 'library' | 'reader'
  const [currentBook, setCurrentBook] = useState(null);

  // Settings State
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [showControls, setShowControls] = useState(true);

  const toggleControls = () => setShowControls(prev => !prev);

  const [readerSettings, setReaderSettings] = useState({
    theme: 'dark', // 'dark' | 'light' | 'sepia'
    fontSize: 100,
    lineHeight: 1.6,
    margin: 10,
    verticalMargin: 0,
    flow: 'paginated', // 'paginated' | 'scrolled'
  });

  // Chat State
  const [messages, setMessages] = useState([
    { role: 'system', content: 'Hello. I am the Habit Architect. I am reading along with you. Ask me anything about the text.' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState('connecting');
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Tactical Streaming State
  const [isTyping, setIsTyping] = useState(false);
  const socketRef = useRef(null);
  const messagesEndRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const chunkBufferRef = useRef("");

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (sidebarOpen) scrollToBottom();
  }, [messages, sidebarOpen, isTyping]);

  // Ultra-Fast Tactical Streaming Logic
  useEffect(() => {
    let animationFrameId;

    const drainBuffer = () => {
      const bufferLen = chunkBufferRef.current.length;

      if (bufferLen > 0) {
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

        animationFrameId = requestAnimationFrame(drainBuffer);
      } else {
        if (!isTyping) {
          setLoading(false);
        } else {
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

  // WebSocket Connection
  const connectWebSocket = () => {
    setConnectionStatus('connecting');
    const agentId = currentBook ? currentBook.id : 'atomic_habits';
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.hostname;
    // Assume backend is on same host, port 8000
    const socket = new WebSocket(`${protocol}//${host}:8000/ws/${sessionId}?agent_id=${agentId}`);
    socketRef.current = socket;

    socket.onopen = () => {
      setConnectionStatus('connected');
    };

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
        socketRef.current.onclose = null;
        socketRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [sessionId, currentBook]);

  // Sync Body Background with Theme
  useEffect(() => {
    const globalBg = {
      dark: '#0d1117',
      light: '#ffffff',
      sepia: '#f4ecd8',
    }[readerSettings.theme];

    document.body.style.backgroundColor = globalBg;
  }, [readerSettings.theme]);

  const handleSendMessage = (e) => {
    e.preventDefault();
    if (!input.trim() || loading || connectionStatus !== 'connected') return;

    const userText = input.trim();
    setMessages(prev => [...prev, { role: 'user', content: userText }]);
    setInput('');
    setLoading(true);
    socketRef.current.send(JSON.stringify({ content: userText }));
  };

  const handleSelectBook = (book) => {
    setCurrentBook(book);
    setView('reader');
    setMessages([
      { role: 'system', content: `Hello. I am the consciousness of ${book.title}. Ask me anything.` }
    ]);
  };

  const handleBackToLibrary = () => {
    setView('library');
    setCurrentBook(null);
  };

  const updateSettings = (newSettings) => {
    setReaderSettings(prev => ({ ...prev, ...newSettings }));
  };

  // Global Theme Background
  const globalBg = {
    dark: '#0d1117',
    light: '#ffffff',
    sepia: '#f4ecd8',
  }[readerSettings.theme];

  return (
    <div
      className="relative h-screen w-screen overflow-hidden text-white font-outfit transition-colors duration-300"
      style={{ backgroundColor: globalBg }}
    >

      {/* Header / Top Bar */}
      <header className={`absolute top-0 left-0 right-0 h-16 bg-black/40 backdrop-blur-md border-b border-white/5 z-[60] flex items-center justify-between px-6 transition-transform duration-300 ${showControls ? 'translate-y-0' : '-translate-y-full'
        }`}>
        <div className="flex items-center gap-3">
          {view === 'reader' && (
            <button
              onClick={handleBackToLibrary}
              className="p-1.5 hover:bg-white/10 rounded-lg text-white/70 hover:text-white transition-colors mr-2"
            >
              <ArrowLeft size={20} />
            </button>
          )}
          <div className="w-8 h-8 rounded-lg bg-accent/10 flex items-center justify-center">
            <Atom size={20} className="text-accent" />
          </div>
          <h1 className="font-bold tracking-tight">
            {currentBook ? currentBook.title : 'Book Consciousness'}
          </h1>
        </div>

        <div className="flex items-center gap-4">
          {/* Connection Status */}
          <div className="hidden sm:flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${connectionStatus === 'connected' ? 'bg-green-500' : 'bg-red-500'}`}></span>
            <span className="text-[10px] uppercase font-bold text-white/50">{connectionStatus}</span>
          </div>

          {view === 'reader' && (
            <button
              onClick={() => setSidebarOpen(true)}
              className="flex items-center gap-2 px-4 py-2 bg-accent hover:bg-accent-dark text-[#0d1117] rounded-full font-bold text-sm transition-all shadow-lg active:scale-95"
            >
              <MessageSquare size={16} strokeWidth={2.5} />
              <span>Ask Agent</span>
            </button>
          )}

          <button
            onClick={() => setSettingsOpen(!settingsOpen)}
            className={`p-2 rounded-full transition-colors ${settingsOpen ? 'bg-white/20 text-white' : 'hover:bg-white/10 text-white/50 hover:text-white'}`}
          >
            <Settings size={20} />
          </button>
        </div>
      </header>

      {/* Settings Panel */}
      {settingsOpen && (
        <ReaderSettingsPanel
          settings={readerSettings}
          updateSettings={updateSettings}
          onClose={() => setSettingsOpen(false)}
        />
      )}

      {/* Main Content Area */}
      <main className={`h-full overflow-hidden ${view === 'library' ? 'pt-16' : ''}`}>
        {view === 'library' ? (
          <div className="h-full overflow-y-auto">
            <Library onSelectBook={handleSelectBook} />
          </div>
        ) : (
          currentBook && (
            <BookReader
              url={currentBook.path}
              settings={readerSettings}
              onToggleControls={toggleControls}
            />
          )
        )}
      </main>

      {/* Chat Sidebar */}
      <ChatSidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        messages={messages}
        loading={loading}
        isTyping={isTyping}
        input={input}
        setInput={setInput}
        handleSendMessage={handleSendMessage}
        messagesEndRef={messagesEndRef}
      />
    </div>
  );
};

export default App;
