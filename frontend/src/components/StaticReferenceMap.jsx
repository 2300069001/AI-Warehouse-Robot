// Static reference map — exactly the code the user supplied, verbatim
// (only the export name and this header comment changed). This does NOT
// reflect live simulation state: robot positions/paths below are fixed
// coordinates, not connected to the backend. See WarehouseMap.jsx for the
// live, data-driven map used everywhere else in the dashboard.

export default function StaticReferenceMap() {
  const robots = [
    { id: "AMR-01", x: 620, y: 120, color: "#38BDF8" },
    { id: "AMR-02", x: 220, y: 320, color: "#22D3EE" },
    { id: "AMR-03", x: 450, y: 500, color: "#34D399" },
    { id: "AMR-04", x: 760, y: 260, color: "#A855F7" },
    { id: "AMR-05", x: 320, y: 420, color: "#F59E0B" },
  ];

  return (
    <div className="w-full bg-[#061B3A] rounded-3xl p-4 shadow-2xl overflow-hidden">
      <svg viewBox="0 0 900 560" className="w-full h-auto rounded-2xl">
        <defs>
          <pattern id="ref-grid" width="50" height="50" patternUnits="userSpaceOnUse">
            <path
              d="M50 0V50M0 50H50"
              stroke="#1E3A5F"
              strokeWidth="1"
            />
          </pattern>

          <filter id="ref-glow">
            <feGaussianBlur stdDeviation="4" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        <rect width="900" height="560" fill="#04162E" />
        <rect width="900" height="560" fill="url(#ref-grid)" />

        <g fill="#0B355E" stroke="#1D4ED8" strokeWidth="1">
          <rect x="80" y="20" width="60" height="170" rx="6" />
          <rect x="80" y="370" width="60" height="150" rx="6" />
          <rect x="760" y="20" width="60" height="170" rx="6" />
          <rect x="760" y="370" width="60" height="150" rx="6" />

          <rect x="300" y="30" width="120" height="120" rx="8" />
          <rect x="300" y="160" width="120" height="70" rx="8" />
        </g>

        <path
          d="M220 320 H650"
          stroke="#22D3EE"
          strokeWidth="10"
          fill="none"
          filter="url(#ref-glow)"
        />

        <path
          d="M450 520 V120"
          stroke="#34D399"
          strokeWidth="10"
          fill="none"
          filter="url(#ref-glow)"
        />

        <path
          d="M620 120 L760 260 L620 420 L320 420"
          stroke="#38BDF8"
          strokeWidth="8"
          fill="none"
          filter="url(#ref-glow)"
        />

        <path
          d="M320 420 C250 340 250 220 280 160"
          stroke="#F59E0B"
          strokeWidth="8"
          fill="none"
          filter="url(#ref-glow)"
        />

        <path
          d="M760 260 V500"
          stroke="#A855F7"
          strokeWidth="8"
          fill="none"
          filter="url(#ref-glow)"
        />

        {robots.map((robot) => (
          <g key={robot.id}>
            <circle
              cx={robot.x}
              cy={robot.y}
              r="28"
              fill={robot.color}
              opacity="0.2"
            />

            <rect
              x={robot.x - 16}
              y={robot.y - 22}
              width="32"
              height="44"
              rx="8"
              fill="#0F172A"
              stroke={robot.color}
              strokeWidth="2"
            />

            <circle cx={robot.x} cy={robot.y - 10} r="3" fill={robot.color} />

            <text
              x={robot.x}
              y={robot.y + 42}
              textAnchor="middle"
              fill={robot.color}
              fontSize="11"
              fontWeight="bold"
            >
              {robot.id}
            </text>
          </g>
        ))}

        {[220, 320, 450, 650].map((x) => (
          <circle
            key={x}
            cx={x}
            cy={320}
            r="6"
            fill="#67E8F9"
            filter="url(#ref-glow)"
          />
        ))}

        {[220, 320, 450].map((y) => (
          <circle
            key={y}
            cx={450}
            cy={y}
            r="6"
            fill="#6EE7B7"
            filter="url(#ref-glow)"
          />
        ))}

        <circle
          cx="450"
          cy="320"
          r="18"
          fill="#0EA5E9"
          stroke="#FFFFFF"
          strokeWidth="2"
          filter="url(#ref-glow)"
        />

        <text
          x="450"
          y="355"
          textAnchor="middle"
          fill="#FFFFFF"
          fontSize="12"
        >
          WAITING / COORDINATION POINT
        </text>

        <polygon points="650,315 665,320 650,325" fill="#22D3EE" />
        <polygon points="445,120 450,105 455,120" fill="#34D399" />
        <polygon points="760,500 755,515 765,515" fill="#A855F7" />
        <polygon points="280,160 270,150 285,148" fill="#F59E0B" />
      </svg>
    </div>
  );
}
