import {
    AreaChart,
    Area,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    CartesianGrid,
} from 'recharts'
import { TrendingUp } from 'lucide-react'

function CustomTooltip({ active, payload }) {
    if (!active || !payload || !payload.length) return null

    return (
        <div
            style={{
                background: 'rgba(30, 30, 46, 0.95)',
                border: '1px solid rgba(108, 112, 134, 0.2)',
                borderRadius: '8px',
                padding: '10px 14px',
                backdropFilter: 'blur(12px)',
                fontSize: '13px',
            }}
        >
            <p style={{ color: '#a6e3a1', fontWeight: 600 }}>
                Compliance: {payload[0]?.value?.toFixed(1)}%
            </p>
            {payload[1] && (
                <p style={{ color: '#f38ba8', fontSize: '12px', marginTop: '4px' }}>
                    Violations: {payload[1]?.value}
                </p>
            )}
        </div>
    )
}

export default function ComplianceChart({ timeline }) {
    // Process timeline data for display
    const chartData = (timeline || []).map((entry, index) => ({
        name: index,
        compliance: entry.compliance_percentage,
        violations: entry.violation_count,
    }))

    return (
        <div className="card">
            <div className="card-header">
                <div className="card-title">
                    <TrendingUp size={16} />
                    Compliance Trend
                </div>
            </div>
            <div className="card-body">
                {chartData.length > 1 ? (
                    <div className="chart-container">
                        <ResponsiveContainer width="100%" height="100%">
                            <AreaChart data={chartData}>
                                <defs>
                                    <linearGradient id="complianceGrad" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="5%" stopColor="#a6e3a1" stopOpacity={0.3} />
                                        <stop offset="95%" stopColor="#a6e3a1" stopOpacity={0} />
                                    </linearGradient>
                                    <linearGradient id="violationGrad" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="5%" stopColor="#f38ba8" stopOpacity={0.2} />
                                        <stop offset="95%" stopColor="#f38ba8" stopOpacity={0} />
                                    </linearGradient>
                                </defs>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(108,112,134,0.1)" />
                                <XAxis
                                    dataKey="name"
                                    hide
                                />
                                <YAxis
                                    domain={[0, 100]}
                                    tick={{ fill: '#6c7086', fontSize: 11 }}
                                    axisLine={false}
                                    tickLine={false}
                                    width={35}
                                />
                                <Tooltip content={<CustomTooltip />} />
                                <Area
                                    type="monotone"
                                    dataKey="compliance"
                                    stroke="#a6e3a1"
                                    strokeWidth={2}
                                    fill="url(#complianceGrad)"
                                    animationDuration={300}
                                />
                                <Area
                                    type="monotone"
                                    dataKey="violations"
                                    stroke="#f38ba8"
                                    strokeWidth={1.5}
                                    fill="url(#violationGrad)"
                                    animationDuration={300}
                                />
                            </AreaChart>
                        </ResponsiveContainer>
                    </div>
                ) : (
                    <div className="empty-state" style={{ padding: '32px 16px' }}>
                        <TrendingUp size={24} />
                        <p>Chart will appear once<br />detection data is collected</p>
                    </div>
                )}
            </div>
        </div>
    )
}
