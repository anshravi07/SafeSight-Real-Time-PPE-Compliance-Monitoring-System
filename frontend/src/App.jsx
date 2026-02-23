import { useState, useEffect, useRef } from 'react'
import { Play, Square, Shield, Wifi, WifiOff } from 'lucide-react'
import useWebSocket from './hooks/useWebSocket'
import LiveFeed from './components/LiveFeed'
import StatsPanel from './components/StatsPanel'
import ViolationLog from './components/ViolationLog'
import ComplianceChart from './components/ComplianceChart'
import { showViolationToast } from './components/AlertToast'

export default function App() {
    const { isConnected, frame, stats, alerts, allAlerts, fps } = useWebSocket()
    const [isStreaming, setIsStreaming] = useState(false)
    const [isLoading, setIsLoading] = useState(false)
    const [videoSource, setVideoSource] = useState('')
    const [overallStats, setOverallStats] = useState(null)
    const [timeline, setTimeline] = useState([])
    const prevAlertsRef = useRef([])

    // Show toast for new alerts
    useEffect(() => {
        if (alerts && alerts.length > 0 && alerts !== prevAlertsRef.current) {
            alerts.forEach((alert) => showViolationToast(alert))
            prevAlertsRef.current = alerts
        }
    }, [alerts])

    // Fetch overall stats periodically
    useEffect(() => {
        const fetchStats = async () => {
            try {
                const res = await fetch('/api/stats')
                if (res.ok) {
                    const data = await res.json()
                    setOverallStats(data)
                    if (data.timeline) {
                        setTimeline(data.timeline)
                    }
                }
            } catch (e) {
                // Backend not ready yet
            }
        }

        fetchStats()
        const interval = setInterval(fetchStats, 3000)
        return () => clearInterval(interval)
    }, [])

    const handleStartStream = async () => {
        setIsLoading(true)
        try {
            const body = videoSource ? { source: videoSource } : {}
            const res = await fetch('/api/stream/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body),
            })
            if (res.ok) {
                setIsStreaming(true)
            }
        } catch (e) {
            console.error('Failed to start stream:', e)
        } finally {
            setIsLoading(false)
        }
    }

    const handleStopStream = async () => {
        try {
            await fetch('/api/stream/stop', { method: 'POST' })
            setIsStreaming(false)
        } catch (e) {
            console.error('Failed to stop stream:', e)
        }
    }

    return (
        <div className="app-container">
            {/* Header */}
            <header className="header">
                <div className="header-brand">
                    <div className="header-logo">
                        <Shield size={22} />
                    </div>
                    <div>
                        <div className="header-title">SafeSight</div>
                        <div className="header-subtitle">PPE Compliance Monitor</div>
                    </div>
                </div>

                <div className="header-controls">
                    {/* Connection status */}
                    <div className={`header-status ${isConnected ? 'online' : 'offline'}`}>
                        <span className={`status-dot ${isConnected ? 'active' : 'inactive'}`} />
                        {isConnected ? (
                            <>
                                <Wifi size={14} />
                                Connected
                            </>
                        ) : (
                            <>
                                <WifiOff size={14} />
                                Disconnected
                            </>
                        )}
                    </div>

                    {/* Stream controls */}
                    {!isStreaming ? (
                        <button
                            className="btn btn-primary"
                            onClick={handleStartStream}
                            disabled={isLoading}
                            id="start-detection-btn"
                        >
                            {isLoading ? (
                                <span className="spinner" />
                            ) : (
                                <Play size={16} />
                            )}
                            Start Detection
                        </button>
                    ) : (
                        <button
                            className="btn btn-danger"
                            onClick={handleStopStream}
                            id="stop-detection-btn"
                        >
                            <Square size={16} />
                            Stop
                        </button>
                    )}
                </div>
            </header>

            {/* Main Content */}
            <main className="main-content">
                {/* Stats Row */}
                <StatsPanel stats={stats || overallStats} />

                {/* Live Feed */}
                <LiveFeed frame={frame} isStreaming={isStreaming} fps={fps} />

                {/* Sidebar */}
                <div className="sidebar">
                    {/* Compliance Chart */}
                    <ComplianceChart timeline={timeline} />

                    {/* Violation Log */}
                    <ViolationLog alerts={allAlerts} />
                </div>
            </main>

            {/* Video source input (collapsible) */}
            <div style={{
                padding: '0 32px 16px',
                display: 'flex',
                justifyContent: 'center',
            }}>
                <div className="source-input-group" style={{ maxWidth: '500px', width: '100%' }}>
                    <input
                        type="text"
                        className="source-input"
                        placeholder="Video source path (leave empty for webcam)"
                        value={videoSource}
                        onChange={(e) => setVideoSource(e.target.value)}
                        id="video-source-input"
                    />
                </div>
            </div>
        </div>
    )
}
