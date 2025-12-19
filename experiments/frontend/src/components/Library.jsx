import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BookOpen, ChevronRight, Library as LibraryIcon } from 'lucide-react';

const Library = ({ onSelectBook }) => {
    const [books, setBooks] = useState([]);

    useEffect(() => {
        fetch('/books.json')
            .then(res => res.json())
            .then(data => setBooks(data))
            .catch(err => console.error("Failed to load library:", err));
    }, []);

    return (
        <div className="min-h-full p-8 md:p-12 lg:p-16 animate-in fade-in duration-700">
            <div className="max-w-6xl mx-auto">
                <header className="mb-12 flex items-center gap-4">
                    <div className="w-12 h-12 rounded-2xl bg-white/5 flex items-center justify-center border border-white/10 shadow-xl">
                        <LibraryIcon size={24} className="text-white" />
                    </div>
                    <div>
                        <h1 className="text-3xl font-black tracking-tight text-white mb-1">Your Library</h1>
                        <p className="text-white/50 text-sm font-medium">Select a consciousness to embody</p>
                    </div>
                </header>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
                    {books.map((book, idx) => (
                        <motion.div
                            key={book.id}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: idx * 0.1 }}
                            onClick={() => onSelectBook(book)}
                            className="group relative aspect-[3/4] bg-[#161b22] rounded-3xl border border-white/5 overflow-hidden cursor-pointer hover:border-accent/50 hover:shadow-2xl hover:shadow-accent/10 transition-all duration-300"
                        >
                            {/* Cover Gradient Placeholder */}
                            <div className={`absolute inset-0 bg-gradient-to-br ${book.coverColor} opacity-20 group-hover:opacity-30 transition-opacity`}></div>

                            <div className="absolute inset-0 p-8 flex flex-col justify-end bg-gradient-to-t from-black/90 via-black/40 to-transparent">
                                <div className="transform transition-transform duration-300 group-hover:-translate-y-2">
                                    <h3 className="text-2xl font-black leading-tight text-white mb-2">{book.title}</h3>
                                    <p className="text-white/60 font-medium">{book.author}</p>
                                </div>

                                <div className="mt-6 flex items-center gap-2 text-accent text-sm font-bold opacity-0 group-hover:opacity-100 transform translate-y-4 group-hover:translate-y-0 transition-all duration-300 delay-75">
                                    <span>Open Book</span>
                                    <ChevronRight size={16} />
                                </div>
                            </div>

                            {/* Shine Effect */}
                            <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none bg-gradient-to-tr from-white/0 via-white/5 to-white/0 translate-x-[-100%] group-hover:translate-x-[100%] transform-gpu"></div>
                        </motion.div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default Library;
