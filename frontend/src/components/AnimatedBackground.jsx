const BLOBS = [
  { color: '#3b82f6', top: '-10%', left: '-5%', size: 42, anim: 'mesh-drift-1', duration: '22s' },
  { color: '#8b5cf6', top: '10%', left: '60%', size: 38, anim: 'mesh-drift-2', duration: '26s' },
  { color: '#10b981', top: '55%', left: '10%', size: 36, anim: 'mesh-drift-3', duration: '30s' },
  { color: '#f59e0b', top: '65%', left: '65%', size: 30, anim: 'mesh-drift-2', duration: '24s' },
]

export default function AnimatedBackground() {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden bg-[#0f1117]">
      {BLOBS.map((b, i) => (
        <div
          key={i}
          className="mesh-blob absolute rounded-full"
          style={{
            top: b.top,
            left: b.left,
            width: `${b.size}vw`,
            height: `${b.size}vw`,
            background: b.color,
            opacity: 0.16,
            filter: 'blur(90px)',
            animation: `${b.anim} ${b.duration} ease-in-out infinite`,
          }}
        />
      ))}
      <div className="absolute inset-0 bg-[#0f1117]/40" />
    </div>
  )
}
