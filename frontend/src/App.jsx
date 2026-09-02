import { useWarehouse } from './hooks/useWarehouse'
import AnimatedBackground from './components/AnimatedBackground'
import WarehouseMap from './components/WarehouseMap'
import StaticReferenceMap from './components/StaticReferenceMap'
import RobotPanel from './components/RobotPanel'
import TaskQueue from './components/TaskQueue'
import MetricsPanel from './components/MetricsPanel'
import FleetStatus from './components/FleetStatus'

export default function App() {
  const { grid, state, connected, history, trails, reset } = useWarehouse()

  return (
    <div className="min-h-screen text-slate-100 p-6">
      <AnimatedBackground />

      <header className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-semibold">Warehouse Digital Twin</h1>
          <p className="text-sm text-slate-500">
            Live multi-robot task allocation &amp; path planning simulation
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-2 text-xs text-slate-400">
            <span
              className={`h-2 w-2 rounded-full ${connected ? 'bg-emerald-400' : 'bg-rose-500'}`}
            />
            {connected ? 'Live' : 'Reconnecting…'}
          </span>
          <button
            onClick={reset}
            className="text-xs px-3 py-1.5 rounded-md bg-slate-800 hover:bg-slate-700 border border-slate-700"
          >
            Reset simulation
          </button>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <section className="lg:col-span-2 space-y-4">
          <div className="rounded-lg border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-4">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-sm font-medium text-slate-400">Warehouse map</h2>
              <span className="text-[10px] uppercase tracking-wide text-amber-400/80 bg-amber-400/10 px-2 py-0.5 rounded">
                Static preview — not live
              </span>
            </div>
            <StaticReferenceMap />
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-4">
            <h2 className="text-sm font-medium text-slate-400 mb-3">Live map (real simulation data)</h2>
            <WarehouseMap grid={grid} state={state} trails={trails} />
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-4">
            <h2 className="text-sm font-medium text-slate-400 mb-3">Task queue</h2>
            <TaskQueue tasks={state?.pending_tasks ?? []} />
          </div>
        </section>

        <section className="space-y-4">
          <div className="rounded-lg border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-4">
            <h2 className="text-sm font-medium text-slate-400 mb-3">Fleet status</h2>
            <FleetStatus
              robots={state?.robots ?? []}
              pendingTaskCount={state?.pending_tasks?.length ?? 0}
              metrics={state?.metrics}
            />
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-4">
            <h2 className="text-sm font-medium text-slate-400 mb-3">Robots</h2>
            <RobotPanel robots={state?.robots ?? []} />
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-4">
            <h2 className="text-sm font-medium text-slate-400 mb-3">Analytics</h2>
            <MetricsPanel metrics={state?.metrics} history={history} />
          </div>
        </section>
      </div>
    </div>
  )
}
