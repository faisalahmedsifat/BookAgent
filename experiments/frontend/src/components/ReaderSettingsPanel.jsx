import React from 'react';
import { Type, AlignJustify, Moon, Sun, Book, Monitor, Smartphone, Layout, X } from 'lucide-react';

const ReaderSettingsPanel = ({ settings, updateSettings, onClose }) => {
    const themes = [
        { id: 'dark', name: 'Dark', bg: '#0d1117', text: '#c9d1d9', icon: Moon },
        { id: 'light', name: 'Light', bg: '#ffffff', text: '#0d1117', icon: Sun },
        { id: 'sepia', name: 'Sepia', bg: '#f4ecd8', text: '#5b4636', icon: Book },
    ];

    return (
        <div className="absolute top-20 right-6 w-80 glass-panel p-6 z-[100] animate-in fade-in slide-in-from-top-4 duration-200">
            <div className="flex items-center justify-between mb-6">
                <h3 className="font-bold text-white flex items-center gap-2">
                    <Type size={18} className="text-accent" />
                    Appearance
                </h3>
                <button onClick={onClose} className="text-white/50 hover:text-white transition-colors">
                    <X size={18} />
                </button>
            </div>

            <div className="space-y-6">
                {/* Navigation Mode */}
                <div className="space-y-2">
                    <label className="text-xs font-bold text-white/50 uppercase tracking-wider">Navigation</label>
                    <div className="grid grid-cols-2 gap-2 bg-black/20 p-1 rounded-lg">
                        <button
                            onClick={() => updateSettings({ flow: 'paginated' })}
                            className={`flex items-center justify-center gap-2 py-2 rounded-md text-sm font-medium transition-all ${settings.flow === 'paginated'
                                ? 'bg-accent/20 text-accent shadow-sm'
                                : 'text-white/50 hover:text-white hover:bg-white/5'
                                }`}
                        >
                            <Book size={16} />
                            Paged
                        </button>
                        <button
                            onClick={() => updateSettings({ flow: 'scrolled' })}
                            className={`flex items-center justify-center gap-2 py-2 rounded-md text-sm font-medium transition-all ${settings.flow === 'scrolled'
                                ? 'bg-accent/20 text-accent shadow-sm'
                                : 'text-white/50 hover:text-white hover:bg-white/5'
                                }`}
                        >
                            <Layout size={16} />
                            Scroll
                        </button>
                    </div>
                </div>

                {/* Theme Selection */}
                <div className="space-y-2">
                    <label className="text-xs font-bold text-white/50 uppercase tracking-wider">Theme</label>
                    <div className="flex gap-3">
                        {themes.map((t) => (
                            <button
                                key={t.id}
                                onClick={() => updateSettings({ theme: t.id })}
                                className={`flex-1 h-16 rounded-xl border transition-all flex flex-col items-center justify-center gap-1 ${settings.theme === t.id
                                    ? 'border-accent ring-2 ring-accent/30 scale-105'
                                    : 'border-white/10 hover:border-white/30 hover:scale-105'
                                    }`}
                                style={{ backgroundColor: t.bg, color: t.text }}
                            >
                                <t.icon size={18} />
                                <span className="text-[10px] font-bold">{t.name}</span>
                            </button>
                        ))}
                    </div>
                </div>

                {/* Font Size */}
                <div className="space-y-3">
                    <div className="flex items-center justify-between">
                        <label className="text-xs font-bold text-white/50 uppercase tracking-wider">Font Size</label>
                        <span className="text-xs font-mono text-accent">{settings.fontSize}%</span>
                    </div>
                    <input
                        type="range"
                        min="80"
                        max="150"
                        step="10"
                        value={settings.fontSize}
                        onChange={(e) => updateSettings({ fontSize: Number(e.target.value) })}
                        className="w-full h-1.5 bg-white/10 rounded-full appearance-none cursor-pointer accent-accent hover:accent-accent-dark"
                    />
                    <div className="flex justify-between text-white/30 px-1">
                        <span className="text-xs">Aa</span>
                        <span className="text-lg">Aa</span>
                    </div>
                </div>

                {/* Line Height */}
                <div className="space-y-3">
                    <div className="flex items-center justify-between">
                        <label className="text-xs font-bold text-white/50 uppercase tracking-wider">Line Height</label>
                        <span className="text-xs font-mono text-accent">{settings.lineHeight}</span>
                    </div>
                    <input
                        type="range"
                        min="1.2"
                        max="2.2"
                        step="0.1"
                        value={settings.lineHeight}
                        onChange={(e) => updateSettings({ lineHeight: Number(e.target.value) })}
                        className="w-full h-1.5 bg-white/10 rounded-full appearance-none cursor-pointer accent-accent hover:accent-accent-dark"
                    />
                </div>

                {/* Side Margins */}
                <div className="space-y-3">
                    <div className="flex items-center justify-between">
                        <label className="text-xs font-bold text-white/50 uppercase tracking-wider">Side Margins</label>
                        <span className="text-xs font-mono text-accent">{settings.margin}%</span>
                    </div>
                    <input
                        type="range"
                        min="0"
                        max="25"
                        step="1"
                        value={settings.margin}
                        onChange={(e) => updateSettings({ margin: Number(e.target.value) })}
                        className="w-full h-1.5 bg-white/10 rounded-full appearance-none cursor-pointer accent-accent hover:accent-accent-dark"
                    />
                </div>

                {/* Vertical Margins */}
                <div className="space-y-3">
                    <div className="flex items-center justify-between">
                        <label className="text-xs font-bold text-white/50 uppercase tracking-wider">Vertical Margins</label>
                        <span className="text-xs font-mono text-accent">{settings.verticalMargin}px</span>
                    </div>
                    <input
                        type="range"
                        min="0"
                        max="100"
                        step="5"
                        value={settings.verticalMargin || 0}
                        onChange={(e) => updateSettings({ verticalMargin: Number(e.target.value) })}
                        className="w-full h-1.5 bg-white/10 rounded-full appearance-none cursor-pointer accent-accent hover:accent-accent-dark"
                    />
                </div>

            </div>
        </div>
    );
};

export default ReaderSettingsPanel;
