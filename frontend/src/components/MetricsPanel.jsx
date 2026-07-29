import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

function Tile({ label, value }) {
  return (
    <div className="rounded-lg bg-slate-800/60 px-4 py-3">
      <div className="text-xs text-slate-500">{label}</div>
      <div className="text-xl font-semibold text-slate-100">{value}</div>
    </div>
  )
}

export default function MetricsPanel({ metrics, history }) {
  if (!metrics) return null
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3">
        <Tile label="Tasks completed" value={metrics.tasks_completed} />
        <Tile label="Throughput/step" value={metrics.throughput_per_step.toFixed(3)} />
        <Tile label="Avg completion" value={`${metrics.avg_completion_time.toFixed(1)} steps`} />
        <Tile label="Avg waiting" value={`${metrics.avg_waiting_time.toFixed(1)} steps`} />
        <Tile label="Distance traveled" value={metrics.total_distance} />
        <Tile label="Collisions avoided" value={metrics.collisions_avoided} />
      </div>
      <div className="rounded-lg bg-slate-800/60 p-3">
        <div className="text-xs text-slate-500 mb-2">Tasks completed over time</div>
        <ResponsiveContainer width="100%" height={140}>
          <LineChart data={history}>
            <XAxis dataKey="t" hide />
            <YAxis width={28} tick={{ fill: '#64748b', fontSize: 10 }} />
            <Tooltip
              contentStyle={{ background: '#1e293b', border: 'none', fontSize: 12 }}
              labelStyle={{ color: '#94a3b8' }}
            />
            <Line
              type="monotone"
              dataKey="tasksCompleted"
              stroke="#60a5fa"
              dot={false}
              strokeWidth={2}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
