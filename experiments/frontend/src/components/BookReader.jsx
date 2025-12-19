import React, { useState } from 'react';
import { ReactReader } from 'react-reader';

const BookReader = ({ url }) => {
    const [location, setLocation] = useState(null);
    const locationChanged = (epubcifi) => {
        setLocation(epubcifi);
    };

    return (
        <div style={{ height: '100vh', width: '100%' }} className="bg-[#0d1117]">
            <div style={{ height: '100%', flexGrow: 1 }}>
                <ReactReader
                    url={url}
                    location={location}
                    locationChanged={locationChanged}
                    theme={{
                        body: {
                            background: '#0d1117',
                            color: '#c9d1d9',
                            fontFamily: 'Outfit, sans-serif'
                        },
                        p: {
                            fontFamily: 'Outfit, sans-serif',
                            lineHeight: '1.6'
                        },
                        h1: { color: '#ffffff' },
                        h2: { color: '#ffffff' },
                        h3: { color: '#ffffff' },
                        a: { color: '#00bcd4' }
                    }}
                    epubOptions={{
                        flow: 'paginated', // or 'scrolled'
                        manager: 'default',
                    }}
                />
            </div>
        </div>
    );
};

export default BookReader;
