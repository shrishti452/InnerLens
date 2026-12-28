
import { useEffect, useState } from 'react'

function CustomCursor() {
    const [position, setPosition] = useState({
        x: -100,
        y: -100
    })

    useEffect(() => {
        const moveCursor = (e) => {
            setPosition({
                x: e.clientX,
                y: e.clientY
            })
        }

        window.addEventListener('mousemove', moveCursor)

        return () => {
            window.removeEventListener('mousemove', moveCursor)
        }
    }, [])

    return (
        <div
            style={{
                position: 'fixed',
                left: `${position.x}px`,
                top: `${position.y}px`,
                width: '24px',
                height: '24px',
                border: '2px solid #b78aff',
                borderRadius: '50%',
                background: 'rgba(183, 138, 255, 0.25)',
                boxShadow: '0 0 15px #a875ff, 0 0 30px rgba(0,220,255,0.5)',
                transform: 'translate(-50%, -50%)',
                pointerEvents: 'none',
                zIndex: 2147483647
            }}
        />
    )
}

export default CustomCursor
