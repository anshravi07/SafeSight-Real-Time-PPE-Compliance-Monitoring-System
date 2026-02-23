import { AlertTriangle } from 'lucide-react'
import toast from 'react-hot-toast'

export function showViolationToast(alert) {
    const typeLabel =
        alert.violation_type === 'missing_helmet'
            ? 'Missing Helmet'
            : alert.violation_type === 'missing_vest'
                ? 'Missing Safety Vest'
                : alert.violation_type === 'missing_both'
                    ? 'Missing Helmet & Vest'
                    : 'PPE Violation'

    toast.custom(
        (t) => (
            <div
                className="violation-toast"
                style={{ opacity: t.visible ? 1 : 0 }}
            >
                <div className="violation-toast-icon">
                    <AlertTriangle size={16} />
                </div>
                <div className="violation-toast-content">
                    <div className="violation-toast-title">⚠️ {typeLabel}</div>
                    <div className="violation-toast-desc">
                        {alert.missing_items?.join(', ') || 'PPE non-compliance detected'}
                    </div>
                </div>
            </div>
        ),
        { duration: 3000 }
    )
}
