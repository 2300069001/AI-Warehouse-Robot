const STATE_LABEL = {
  IDLE: 'Idle',
  TO_PICKUP: 'To pickup',
  TO_DELIVERY: 'To delivery',
  TO_CHARGE: 'To charge',
  CHARGING: 'Charging',
}

const STATE_COLOR = {
  IDLE: 'text-slate-400',
  TO_PICKUP: 'text-blue-400',
  TO_DELIVERY: 'text-emerald-400',
  TO_CHARGE: 'text-amber-400',
  CHARGING: 'text-amber-300',
}

export default function RobotPanel({ robots }) {
  return (
    <div className="space-y-2">
      {robots.map((r) => (
        <div key={r.id} className="flex items-center gap-3 rounded-md bg-slate-800/60 px-3 py-2">
          <span className="w-5 text-sm font-semibold text-slate-300">#{r.id}</span>
          <div className="flex-1">
            <div className="flex justify-between text-xs mb-1">
              <span className={STATE_COLOR[r.state]}>{STATE_LABEL[r.state]}</span>
              <span className="text-slate-500">{r.battery.toFixed(0)}%</span>
            </div>
            <div className="h-1.5 rounded-full bg-slate-700 overflow-hidden">
              <div
                className={`h-full ${r.battery > 30 ? 'bg-emerald-500' : 'bg-rose-500'}`}
                style={{ width: `${r.battery}%` }}
              />
            </div>
          </div>
          <span className="text-xs text-slate-500 w-16 text-right">
            {r.tasks_completed} done
          </span>
        </div>
      ))}
    </div>
  )
}
