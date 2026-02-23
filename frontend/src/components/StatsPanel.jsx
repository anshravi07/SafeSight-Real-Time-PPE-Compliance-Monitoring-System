import { Users, ShieldCheck, ShieldAlert, TrendingUp } from 'lucide-react'

export default function StatsPanel({ stats }) {
    const totalPersons = stats?.total_persons || 0
    const compliant = stats?.compliant_count || 0
    const violations = stats?.violation_count || 0
    const compliancePct = stats?.compliance_percentage ?? 100

    const statCards = [
        {
            id: 'total-detected',
            label: 'Persons Detected',
            value: totalPersons,
            icon: <Users size={20} />,
            color: 'blue',
        },
        {
            id: 'compliant-count',
            label: 'Compliant',
            value: compliant,
            icon: <ShieldCheck size={20} />,
            color: 'green',
        },
        {
            id: 'violation-count',
            label: 'Violations',
            value: violations,
            icon: <ShieldAlert size={20} />,
            color: 'red',
        },
        {
            id: 'compliance-pct',
            label: 'Compliance Rate',
            value: `${compliancePct}%`,
            icon: <TrendingUp size={20} />,
            color: 'yellow',
        },
    ]

    return (
        <div className="stats-grid">
            {statCards.map((stat) => (
                <div className={`stat-card ${stat.color}`} key={stat.id} id={stat.id}>
                    <div className={`stat-icon ${stat.color}`}>{stat.icon}</div>
                    <div className="stat-value">{stat.value}</div>
                    <div className="stat-label">{stat.label}</div>
                </div>
            ))}
        </div>
    )
}
