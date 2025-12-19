import React, { useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import {
    Send,
    Terminal,
    X,
    Zap,
    Layout,
    Atom
} from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs) {
    return twMerge(clsx(inputs));
}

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
                "max-w-[90%] px-5 py-4 rounded-2xl relative transition-all duration-500",
                isAgent
                    ? "bg-[#161b22]/80 border border-white/5 rounded-bl-none shadow-lg backdrop-blur-sm"
                    : "bg-accent border border-accent/20 text-[#0d1117] font-semibold rounded-br-none shadow-accent-glow"
            )}>
                {/* Avatar Icon */}
                {isAgent && (
                    <div className="absolute -left-10 top-1 hidden sm:block opacity-0 group-hover:opacity-100 transition-all duration-300">
                        <div className="w-8 h-8 rounded-lg bg-[#0d1117] border border-white/10 flex items-center justify-center shadow-lg">
                            {isSystem ? <Layout size={14} className="text-[#8b949e]" /> : <Atom size={14} className="text-accent" />}
                        </div>
                    </div>
                )}

                <div className={cn(
                    "prose prose-invert prose-sm max-w-none prose-p:leading-[1.6] prose-strong:text-white",
                    !isAgent && "prose-p:text-[#0d1117] prose-strong:text-[#0d1117] prose-headings:text-[#0d1117]"
                )}>
                    <ReactMarkdown>
                        {msg.content}
                    </ReactMarkdown>
                    {isLatest && isStreaming && <span className="terminal-cursor !bg-white/40"></span>}
                </div>

                <div className={cn(
                    "mt-2 text-[9px] font-black opacity-30 uppercase tracking-[0.1em] flex items-center gap-1.5",
                    !isAgent && "text-[#0d1117] opacity-60"
                )}>
                    {isAgent ? (isSystem ? 'KERNEL:STATUS' : 'SYSTEM:CORE_GEN') : 'USER:CMD_INIT'}
                </div>
            </div>
        </motion.div>
    );
};

const ChatSidebar = ({ isOpen, onClose, messages, loading, isTyping, input, setInput, handleSendMessage, messagesEndRef }) => {

    return (
        <AnimatePresence>
            {isOpen && (
                <>
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={onClose}
                        className="fixed inset-0 bg-black/40 backdrop-blur-[2px] z-40 lg:hidden cursor-pointer"
                    />
                    <motion.aside
                        initial={{ x: '100%' }}
                        animate={{ x: 0 }}
                        exit={{ x: '100%' }}
                        transition={{ type: 'spring', damping: 30, stiffness: 300 }}
                        className="fixed inset-y-0 right-0 w-full sm:w-[450px] bg-[#0d1117]/95 border-l border-white/10 z-50 flex flex-col shadow-2xl backdrop-blur-xl"
                    >
                        {/* Header */}
                        <header className="px-6 py-4 border-b border-white/5 flex justify-between items-center bg-black/20">
                            <div className="flex items-center gap-3">
                                <div className="w-8 h-8 rounded-lg bg-accent/10 border border-accent/20 flex items-center justify-center">
                                    <Atom size={18} className="text-accent" />
                                </div>
                                <div>
                                    <h2 className="font-bold text-sm">Neural Interface</h2>
                                    <div className="text-[10px] text-accent font-mono opacity-80">ACTIVE LINK</div>
                                </div>
                            </div>
                            <button onClick={onClose} className="p-2 hover:bg-white/5 rounded-lg text-[#8b949e] hover:text-white transition-colors">
                                <X size={20} />
                            </button>
                        </header>

                        {/* Chat Area */}
                        <div className="flex-1 overflow-y-auto px-4 py-6 flex flex-col gap-6 scrollbar-thin scrollbar-thumb-white/10 hover:scrollbar-thumb-white/20">
                            <AnimatePresence initial={false} mode="popLayout">
                                {messages.map((msg, idx) => (
                                    <MessageBubble
                                        key={idx}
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
                                    className="flex items-center gap-3 self-start pl-2"
                                >
                                    <Zap size={16} className="text-accent animate-pulse" />
                                    <span className="text-xs text-accent/50 font-mono animate-pulse">Computing...</span>
                                </motion.div>
                            )}
                            <div ref={messagesEndRef} className="h-4" />
                        </div>

                        {/* Input Area */}
                        <footer className="p-4 border-t border-white/5 bg-black/30">
                            <form onSubmit={handleSendMessage} className="relative group">
                                <textarea
                                    value={input}
                                    onChange={(e) => setInput(e.target.value)}
                                    onKeyDown={(e) => {
                                        if (e.key === 'Enter' && !e.shiftKey) {
                                            e.preventDefault();
                                            handleSendMessage(e);
                                        }
                                    }}
                                    placeholder="Query the book consciousness..."
                                    rows={1}
                                    className="w-full bg-[#161b22] border border-white/10 rounded-xl pl-4 pr-12 py-3.5 focus:outline-none focus:border-accent/30 focus:bg-[#1c2128] transition-all placeholder:text-[#484f58] text-sm resize-none shadow-inner"
                                    style={{ minHeight: '52px' }}
                                />
                                <button
                                    type="submit"
                                    disabled={loading || !input.trim()}
                                    className="absolute right-2 top-1/2 -translate-y-1/2 p-2 bg-accent/10 hover:bg-accent text-accent hover:text-[#0d1117] rounded-lg transition-all disabled:opacity-0 disabled:scale-75"
                                >
                                    <Send size={18} strokeWidth={2.5} />
                                </button>
                            </form>
                        </footer>
                    </motion.aside>
                </>
            )}
        </AnimatePresence>
    );
};

export default ChatSidebar;
