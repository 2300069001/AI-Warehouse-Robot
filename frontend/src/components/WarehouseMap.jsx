// Sci-fi AMR-ops visual style (grid lines, glow rings, motion trails)
// layered over the SAME data-driven coordinate system as before — every
// shelf/station/robot position still comes straight from the live grid and
// state props. Nothing here is decorative-only; it's a re-skin, not a
// static background swap (see project notes on why a literal static-image
// swap would break robot/grid alignment).

const ROBOT_COLORS = [
  '#60a5fa', '#f97316', '#34d399', '#f472b6',
  '#a78bfa', '#fbbf24', '#22d3ee', '#fb7185',
]

const CELL = 32

export default function WarehouseMap({ grid, state, trails = {} }) {
  if (!grid) {
    return (
      <div className="flex h-full items-center justify-center text-slate-500">
        Loading grid…
      </div>
    )
  }

  const width = grid.cols * CELL
  const height = grid.rows * CELL

  return (
    <div className="animated-map-bg rounded-lg border border-slate-800 overflow-hidden shadow-lg shadow-cyan-950/40">
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto block">
        <defs>
          <pattern id="grid-lines" width={CELL} height={CELL} patternUnits="userSpaceOnUse">
            <path
              d={`M ${CELL} 0 L 0 0 0 ${CELL}`}
              fill="none"
              stroke="#38bdf8"
              strokeOpacity="0.12"
              strokeWidth="1"
            />
          </pattern>
          <linearGradient id="shelf-fill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#334155" />
            <stop offset="100%" stopColor="#1e293b" />
          </linearGradient>
          <filter id="glow" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="2.2" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <filter id="glow-strong" x="-150%" y="-150%" width="400%" height="400%">
            <feGaussianBlur stdDeviation="3.5" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          {ROBOT_COLORS.map((color, i) => (
            <marker
              key={i}
              id={`arrow-${i}`}
              viewBox="0 0 10 10"
              refX="8"
              refY="5"
              markerWidth="5"
              markerHeight="5"
              orient="auto-start-reverse"
            >
              <path d="M 0 0 L 10 5 L 0 10 z" fill={color} />
            </marker>
          ))}
        </defs>

        {/* graph-paper grid, matching the reference art's tech-floor feel */}
        <rect x="0" y="0" width={width} height={height} fill="url(#grid-lines)" />

        {grid.shelves.map(([r, c]) => {
          const x = c * CELL + 2
          const y = r * CELL + 2
          const w = CELL - 4
          const h = CELL - 4
          return (
            <g key={`shelf-${r}-${c}`}>
              <rect x={x} y={y} width={w} height={h} rx={3}
                    fill="url(#shelf-fill)" stroke="#22d3ee" strokeOpacity="0.18" />
              {/* rack-level divider lines, evoking warehouse shelving */}
              <line x1={x + 3} y1={y + h * 0.4} x2={x + w - 3} y2={y + h * 0.4}
                    stroke="#22d3ee" strokeOpacity="0.15" strokeWidth="1" />
              <line x1={x + 3} y1={y + h * 0.7} x2={x + w - 3} y2={y + h * 0.7}
                    stroke="#22d3ee" strokeOpacity="0.15" strokeWidth="1" />
            </g>
          )
        })}

        {grid.delivery_points.map(([r, c]) => {
          const cx = c * CELL + CELL / 2
          const cy = r * CELL + CELL / 2
          return (
            <g key={`del-${r}-${c}`} className="station-pulse" filter="url(#glow-strong)">
              <circle cx={cx} cy={cy} r={CELL * 0.36} fill="none" stroke="#34d399" strokeWidth="1.5" />
              <circle cx={cx} cy={cy} r={CELL * 0.14} fill="#34d399" />
            </g>
          )
        })}

        {grid.charging_points.map(([r, c]) => {
          const cx = c * CELL + CELL / 2
          const cy = r * CELL + CELL / 2
          return (
            <g key={`chg-${r}-${c}`} className="station-pulse" filter="url(#glow-strong)">
              <rect
                x={cx - CELL * 0.3} y={cy - CELL * 0.3}
                width={CELL * 0.6} height={CELL * 0.6}
                rx={4} fill="none" stroke="#fbbf24" strokeWidth="1.5"
              />
              <path
                d={`M ${cx + 2} ${cy - 8} L ${cx - 4} ${cy + 2} L ${cx} ${cy + 2} L ${cx - 2} ${cy + 8} L ${cx + 4} ${cy - 2} L ${cx} ${cy - 2} Z`}
                fill="#fbbf24"
              />
            </g>
          )
        })}

        {/* motion trails: each robot's real last hop, neon directional beam */}
        {state?.robots.map((robot) => {
          const trail = trails[robot.id]
          if (!trail) return null
          const colorIdx = robot.id % ROBOT_COLORS.length
          const color = ROBOT_COLORS[colorIdx]
          const [fr, fc] = trail.from
          const [tr, tc] = trail.to
          return (
            <line
              key={`trail-${robot.id}`}
              x1={fc * CELL + CELL / 2} y1={fr * CELL + CELL / 2}
              x2={tc * CELL + CELL / 2} y2={tr * CELL + CELL / 2}
              stroke={color} strokeWidth="4.5" strokeLinecap="round"
              opacity="0.7" filter="url(#glow-strong)"
              markerEnd={`url(#arrow-${colorIdx})`}
            />
          )
        })}

        {state?.robots.map((robot) => {
          const [r, c] = robot.position
          const cx = c * CELL + CELL / 2
          const cy = r * CELL + CELL / 2
          const color = ROBOT_COLORS[robot.id % ROBOT_COLORS.length]
          const batteryFrac = robot.battery / 100
          const active = robot.state !== 'IDLE' && robot.state !== 'CHARGING'
          return (
            <g key={robot.id}>
              {active && (
                <circle
                  cx={cx} cy={cy} r={10}
                  fill="none" stroke={color} strokeWidth="1.5"
                  className="pulse-ring"
                />
              )}
              <rect
                x={cx - CELL * 0.32} y={cy - CELL * 0.32}
                width={CELL * 0.64} height={CELL * 0.64}
                rx={6} fill={color} filter="url(#glow)"
                stroke="#0f172a" strokeWidth="1"
              />
              <circle cx={cx} cy={cy - CELL * 0.2} r={2} fill="#0f172a" opacity="0.6" />
              <text
                x={cx} y={cy + 4}
                textAnchor="middle" fontSize={11} fontWeight="700"
                fill="#0f172a"
              >
                {robot.id}
              </text>
              <rect
                x={cx - CELL * 0.35} y={cy - CELL * 0.48}
                width={CELL * 0.7 * batteryFrac} height={3}
                fill={batteryFrac > 0.3 ? '#34d399' : '#f87171'}
              />
            </g>
          )
        })}
      </svg>
    </div>
  )
}
