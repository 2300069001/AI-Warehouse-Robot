export default function TaskQueue({ tasks }) {
  if (!tasks.length) {
    return <p className="text-sm text-slate-500">No pending tasks.</p>
  }
  return (
    <div className="max-h-64 overflow-y-auto space-y-1">
      {tasks.map((t) => (
        <div
          key={t.task_id}
          className="flex items-center justify-between rounded bg-slate-800/60 px-3 py-1.5 text-xs"
        >
          <span className="text-slate-300">#{t.task_id}</span>
          <span className="text-slate-500">
            ({t.pickup[0]},{t.pickup[1]}) → ({t.delivery[0]},{t.delivery[1]})
          </span>
          <span
            className={
              t.status === 'ASSIGNED' ? 'text-blue-400' : 'text-slate-500'
            }
          >
            {t.status}
          </span>
        </div>
      ))}
    </div>
  )
}
