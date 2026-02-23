import { Video, VideoOff } from 'lucide-react'

export default function LiveFeed({ frame, isStreaming, fps }) {
    return (
        <div className="card live-feed-card">
            <div className="card-header">
                <div className="card-title">
                    <Video size={16} />
                    Live Detection Feed
                </div>
                {isStreaming && fps > 0 && (
                    <span className="fps-badge" style={{ position: 'static' }}>
                        {fps} FPS
                    </span>
                )}
            </div>
            <div className="card-body" style={{ padding: '12px' }}>
                <div className="live-feed">
                    {frame ? (
                        <>
                            <img
                                src={`data:image/jpeg;base64,${frame}`}
                                alt="Live PPE Detection Feed"
                                id="live-feed-image"
                            />
                            {isStreaming && (
                                <div className="live-badge">
                                    <span className="live-badge-dot"></span>
                                    LIVE
                                </div>
                            )}
                        </>
                    ) : (
                        <div className="live-feed-placeholder">
                            <VideoOff size={48} />
                            <p>
                                {isStreaming
                                    ? 'Connecting to video stream...'
                                    : 'Click "Start Detection" to begin monitoring'}
                            </p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
