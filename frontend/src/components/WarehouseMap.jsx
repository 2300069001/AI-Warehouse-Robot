const ROBOT_COLORS = [
  '#60a5fa', '#f97316', '#34d399', '#f472b6',
  '#a78bfa', '#fbbf24', '#22d3ee', '#fb7185',
]

const CELL = 32

export default function WarehouseMap({ grid, state }) {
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
    <div className="animated-map-bg rounded-lg border border-slate-800 overflow-hidden">
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="w-full h-auto block"
    >
      {grid.shelves.map(([r, c]) => (
        <rect
          key={`shelf-${r}-${c}`}
          x={c * CELL + 2}
          y={r * CELL + 2}
          width={CELL - 4}
          height={CELL - 4}
          rx={3}
          fill="#334155"
        />
      ))}

      {grid.delivery_points.map(([r, c]) => (
        <rect
          key={`del-${r}-${c}`}
          x={c * CELL + 2}
          y={r * CELL + 2}
          width={CELL - 4}
          height={CELL - 4}
          rx={3}
          fill="#34d399"
          opacity={0.35}
        />
      ))}

      {grid.charging_points.map(([r, c]) => (
        <rect
          key={`chg-${r}-${c}`}
          x={c * CELL + 2}
          y={r * CELL + 2}
          width={CELL - 4}
          height={CELL - 4}
          rx={3}
          fill="#fbbf24"
          opacity={0.35}
        />
      ))}

      {state?.robots.map((robot) => {
        const [r, c] = robot.position
        const cx = c * CELL + CELL / 2
        const cy = r * CELL + CELL / 2
        const color = ROBOT_COLORS[robot.id % ROBOT_COLORS.length]
        const batteryFrac = robot.battery / 100
        return (
          <g key={robot.id}>
            <circle cx={cx} cy={cy} r={CELL * 0.32} fill={color} />
            <text
              x={cx}
              y={cy + 4}
              textAnchor="middle"
              fontSize={11}
              fill="#0f1117"
              fontWeight="600"
            >
              {robot.id}
            </text>
            <rect
              x={cx - CELL * 0.35}
              y={cy - CELL * 0.48}
              width={CELL * 0.7 * batteryFrac}
              height={3}
              fill={batteryFrac > 0.3 ? '#34d399' : '#f87171'}
            />
          </g>
        )
      })}
    </svg>
    </div>
  )
}
