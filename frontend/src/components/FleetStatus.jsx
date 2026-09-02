// Real-data fleet summary. Every number here is derived directly from the
// live `robots`/`metrics` state — no fabricated fields (no fake "collision
// alerts" or "efficiency %" invented just to fill a stat card).

function Stat({ label, value, color = 'text-slate-100' }) {
  return (
    <div className="rounded-md bg-slate-800/60 px-3 py-2">
      <div className="text-[10px] uppercase tracking-wide text-slate-500">{label}</div>
      <div className={`text-lg font-semibold ${color}`}>{value}</div>
    </div>
  )
}

export default function FleetStatus({ robots = [], pendingTaskCount = 0, metrics }) {
  const total = robots.length
  const charging = robots.filter((r) => r.state === 'CHARGING').length
  const idle = robots.filter((r) => r.state === 'IDLE').length
  const active = total - charging - idle

  return (
    <div className="grid grid-cols-2 gap-2">
      <Stat label="Total robots" value={total} />
      <Stat label="Active" value={active} color="text-cyan-400" />
      <Stat label="Idle" value={idle} color="text-slate-400" />
      <Stat label="Charging" value={charging} color="text-amber-400" />
      <Stat label="Pending tasks" value={pendingTaskCount} />
      <Stat label="Deliveries" value={metrics?.tasks_completed ?? '—'} color="text-emerald-400" />
    </div>
  )
}
