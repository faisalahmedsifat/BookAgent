import React, { useState } from 'react';
import { ReactReader, ReactReaderStyle } from 'react-reader';

const BookReader = ({ url, settings, onToggleControls }) => {
    const [location, setLocation] = useState(null);
    const renditionRef = React.useRef(null);
    const touchStartRef = React.useRef(null);
    const touchEndRef = React.useRef(null);

    const locationChanged = (epubcifi) => {
        setLocation(epubcifi);
    };

    const ownStyles = {
        ...ReactReaderStyle,
        arrow: {
            display: 'none',
        },
        tocArea: {
            display: 'none',
        },
        tocButton: {
            display: 'none',
        },
        footer: {
            display: 'none',
        },
        titleArea: {
            display: 'none',
        },
        readerArea: {
            ...ReactReaderStyle.readerArea,
            backgroundColor: 'transparent',
            transition: 'background-color 0.3s ease',
        }
    };

    // Construct theme based on settings
    const readerTheme = React.useMemo(() => {
        const colors = {
            dark: { bg: '#0d1117', fg: '#c9d1d9', h: '#ffffff', a: '#58a6ff' },
            light: { bg: '#ffffff', fg: '#0d1117', h: '#000000', a: '#0969da' },
            sepia: { bg: '#f4ecd8', fg: '#5b4636', h: '#433422', a: '#d73a49' },
        }[settings?.theme || 'dark'];

        return {
            body: {
                background: colors.bg,
                color: colors.fg,
                fontFamily: 'Outfit, sans-serif',
                fontSize: `${settings?.fontSize || 100}%`,
                lineHeight: `${settings?.lineHeight || 1.6}`,
                paddingTop: `${settings?.verticalMargin || 0}px !important`,
                paddingBottom: `${settings?.verticalMargin || 0}px !important`,
                paddingLeft: `${settings?.margin || 10}% !important`,
                paddingRight: `${settings?.margin || 10}% !important`,
            },
            p: {
                fontFamily: 'Outfit, sans-serif',
                lineHeight: `${settings?.lineHeight || 1.6}`,
                fontSize: '100%',
                marginBottom: '1em',
            },
            h1: { color: colors.h },
            h2: { color: colors.h },
            h3: { color: colors.h },
            a: { color: colors.a },
            '::selection': {
                background: 'rgba(88, 166, 255, 0.3)',
            }
        };
    }, [settings]);

    // Update Rendition when settings change
    React.useEffect(() => {
        if (renditionRef.current) {
            const colors = {
                dark: { bg: '#0d1117', fg: '#c9d1d9' },
                light: { bg: '#ffffff', fg: '#0d1117' },
                sepia: { bg: '#f4ecd8', fg: '#5b4636' },
            }[settings?.theme || 'dark'];

            renditionRef.current.themes.default({
                body: {
                    background: colors.bg,
                    color: colors.fg,
                    paddingTop: `${settings?.verticalMargin || 0}px !important`,
                    paddingBottom: `${settings?.verticalMargin || 0}px !important`,
                    paddingLeft: `${settings?.margin || 10}% !important`,
                    paddingRight: `${settings?.margin || 10}% !important`,
                }
            });

            renditionRef.current.themes.fontSize(`${settings?.fontSize || 100}%`);
        }
    }, [settings]);

    // Keyboard navigation
    React.useEffect(() => {
        const handleKeyPress = (e) => {
            if (!renditionRef.current) return;
            if (e.key === 'ArrowRight') renditionRef.current.next();
            if (e.key === 'ArrowLeft') renditionRef.current.prev();
        };

        window.addEventListener('keydown', handleKeyPress);
        return () => window.removeEventListener('keydown', handleKeyPress);
    }, []);

    // Swipe navigation logic
    const handleTouchStart = (e) => {
        touchStartRef.current = e.targetTouches[0].clientX;
    };

    const handleTouchEnd = (e) => {
        touchEndRef.current = e.changedTouches[0].clientX;
        handleSwipe();
    };

    const handleSwipe = () => {
        if (!touchStartRef.current || !touchEndRef.current || !renditionRef.current) return;

        const distance = touchStartRef.current - touchEndRef.current;
        const isLeftSwipe = distance > 50;
        const isRightSwipe = distance < -50;

        if (isLeftSwipe) {
            renditionRef.current.next();
        }
        if (isRightSwipe) {
            renditionRef.current.prev();
        }

        // Reset
        touchStartRef.current = null;
        touchEndRef.current = null;
    };

    // Background color based on theme for the container
    const containerBg = {
        dark: '#0d1117',
        light: '#ffffff',
        sepia: '#f4ecd8',
    }[settings.theme];

    return (
        <div
            style={{ height: '100vh', width: '100%', backgroundColor: containerBg }}
            className="relative group transition-colors duration-300 book-reader-container"
            onTouchStart={handleTouchStart}
            onTouchEnd={handleTouchEnd}
        >
            {/* Invisible Navigation Zones - Only show if paginated */}
            {settings.flow === 'paginated' && (
                <>
                    <div
                        className="absolute left-0 top-0 h-full w-[15%] z-50 cursor-pointer"
                        onClick={() => renditionRef.current?.prev()}
                        title="Previous Page"
                    />
                    {/* Center Zone for Immersive Mode Toggle */}
                    <div
                        className="absolute left-[15%] top-0 h-full w-[70%] z-50 cursor-pointer"
                        onClick={onToggleControls}
                        title="Toggle Controls"
                    />
                    <div
                        className="absolute right-0 top-0 h-full w-[15%] z-50 cursor-pointer"
                        onClick={() => renditionRef.current?.next()}
                        title="Next Page"
                    />
                </>
            )}

            {/* Center Zone for Immersive Mode Toggle in Scroll Mode */}
            {settings.flow === 'scrolled' && (
                <div
                    className="absolute left-[10%] top-0 h-full w-[80%] z-50 cursor-pointer"
                    onClick={onToggleControls}
                    title="Toggle Controls"
                />
            )}

            <div style={{ height: '100%', width: '100%' }}>
                <ReactReader
                    url={url}
                    location={location}
                    locationChanged={locationChanged}
                    getRendition={(rendition) => {
                        renditionRef.current = rendition;
                        // Apply initial theme/settings manually
                        const colors = {
                            dark: { bg: '#0d1117', fg: '#c9d1d9' },
                            light: { bg: '#ffffff', fg: '#0d1117' },
                            sepia: { bg: '#f4ecd8', fg: '#5b4636' },
                        }[settings?.theme || 'dark'];

                        rendition.themes.fontSize(`${settings?.fontSize || 100}%`);
                        rendition.themes.default({
                            body: {
                                background: colors.bg,
                                color: colors.fg,
                                paddingTop: `${settings?.verticalMargin || 0}px !important`,
                                paddingBottom: `${settings?.verticalMargin || 0}px !important`,
                                paddingLeft: `${settings?.margin || 10}% !important`,
                                paddingRight: `${settings?.margin || 10}% !important`,
                            }
                        });
                    }}
                    readerStyles={ownStyles}
                    theme={readerTheme}
                    epubOptions={{
                        flow: settings.flow, // 'paginated' or 'scrolled'
                        manager: 'default',
                    }}
                />
            </div>
        </div>
    );
};

export default BookReader;
