import { useRef, useEffect, useState, useCallback } from 'react'

const WS_URL = `ws://${window.location.hostname}:8000/ws/stream`

export default function useWebSocket() {
    const wsRef = useRef(null)
    const reconnectTimerRef = useRef(null)
    const [isConnected, setIsConnected] = useState(false)
    const [frame, setFrame] = useState(null)
    const [stats, setStats] = useState(null)
    const [alerts, setAlerts] = useState([])
    const [fps, setFps] = useState(0)
    const [allAlerts, setAllAlerts] = useState([])

    const connect = useCallback(() => {
        if (wsRef.current?.readyState === WebSocket.OPEN) return

        try {
            const ws = new WebSocket(WS_URL)

            ws.onopen = () => {
                console.log('[SafeSight] WebSocket connected')
                setIsConnected(true)
            }

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data)

                    if (data.type === 'frame') {
                        setFrame(data.frame)
                        setStats(data.stats)
                        setFps(data.fps || 0)

                        if (data.alerts && data.alerts.length > 0) {
                            setAlerts(data.alerts)
                            setAllAlerts(prev => [...data.alerts, ...prev].slice(0, 200))
                        }
                    } else if (data.type === 'error') {
                        console.error('[SafeSight] Stream error:', data.message)
                    }
                } catch (e) {
                    console.error('[SafeSight] Parse error:', e)
                }
            }

            ws.onclose = () => {
                console.log('[SafeSight] WebSocket disconnected')
                setIsConnected(false)
                // Auto-reconnect after 3 seconds
                reconnectTimerRef.current = setTimeout(connect, 3000)
            }

            ws.onerror = (error) => {
                console.error('[SafeSight] WebSocket error:', error)
                ws.close()
            }

            wsRef.current = ws
        } catch (e) {
            console.error('[SafeSight] Connection failed:', e)
            reconnectTimerRef.current = setTimeout(connect, 3000)
        }
    }, [])

    const disconnect = useCallback(() => {
        if (reconnectTimerRef.current) {
            clearTimeout(reconnectTimerRef.current)
        }
        if (wsRef.current) {
            wsRef.current.close()
            wsRef.current = null
        }
        setIsConnected(false)
    }, [])

    useEffect(() => {
        connect()
        return () => disconnect()
    }, [connect, disconnect])

    return {
        isConnected,
        frame,
        stats,
        alerts,
        allAlerts,
        fps,
        connect,
        disconnect,
    }
}
