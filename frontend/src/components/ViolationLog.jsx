import { AlertTriangle, HardHat, Shirt, Shield } from 'lucide-react'

function getViolationIcon(type) {
    switch (type) {
        case 'missing_helmet':
            return { icon: <HardHat size={16} />, className: 'helmet' }
        case 'missing_vest':
            return { icon: <Shirt size={16} />, className: 'vest' }
        case 'missing_both':
            return { icon: <AlertTriangle size={16} />, className: 'both' }
        default:
            return { icon: <Shield size={16} />, className: 'both' }
    }
}

function formatTime(timestamp) {
    if (!timestamp) return ''
    try {
        const date = new Date(timestamp)
        return date.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
        })
    } catch {
        return timestamp
    }
}

function getViolationLabel(type) {
    switch (type) {
        case 'missing_helmet':
            return 'Missing Helmet'
        case 'missing_vest':
            return 'Missing Safety Vest'
        case 'missing_both':
            return 'Missing Helmet & Vest'
        default:
            return 'PPE Violation'
    }
}

export default function ViolationLog({ alerts }) {
    return (
        <div className="card violation-log">
            <div className="card-header">
                <div className="card-title">
                    <AlertTriangle size={16} />
                    Violation Log
                    {alerts.length > 0 && (
                        <span
                            style={{
                                background: 'rgba(243, 139, 168, 0.15)',
                                color: 'var(--accent-red)',
                                padding: '2px 8px',
                                borderRadius: 'var(--radius-full)',
                                fontSize: '11px',
                                fontWeight: 700,
                            }}
                        >
                            {alerts.length}
                        </span>
                    )}
                </div>
            </div>
            <div className="violation-list">
                {alerts.length === 0 ? (
                    <div className="empty-state">
                        <Shield size={32} />
                        <p>No violations detected yet.<br />All clear! ✅</p>
                    </div>
                ) : (
                    alerts.map((alert, index) => {
                        const { icon, className } = getViolationIcon(alert.violation_type)
                        return (
                            <div className="violation-item" key={`${alert.timestamp}-${index}`}>
                                <div className={`violation-icon ${className}`}>{icon}</div>
                                <div className="violation-details">
                                    <div className="violation-type">
                                        {getViolationLabel(alert.violation_type)}
                                    </div>
                                    <div className="violation-time">
                                        {formatTime(alert.timestamp)}
                                    </div>
                                    {alert.missing_items && alert.missing_items.length > 0 && (
                                        <div className="violation-missing">
                                            {alert.missing_items.map((item) => (
                                                <span
                                                    className={`violation-tag ${item}`}
                                                    key={item}
                                                >
                                                    {item}
                                                </span>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            </div>
                        )
                    })
                )}
            </div>
        </div>
    )
}
