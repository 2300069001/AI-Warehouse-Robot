import { useEffect, useRef, useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'
const WS_BASE = API_BASE.replace(/^http/, 'ws')

export function useWarehouse() {
  const [grid, setGrid] = useState(null)
  const [state, setState] = useState(null)
  const [connected, setConnected] = useState(false)
  const [history, setHistory] = useState([])
  const [trails, setTrails] = useState({})
  const wsRef = useRef(null)
  const prevPositionsRef = useRef({})

  useEffect(() => {
    let cancelled = false
    let retryTimer

    // Unlike the WebSocket below, a plain fetch has no built-in retry â€” if
    // this runs before the backend is up (or mid hot-reload), it used to
    // fail once and give up forever, leaving the map stuck on "Loading
    // gridâ€¦" even after the backend came online. Retry until it succeeds.
    function loadGrid() {
      fetch(`${import.meta.env.BASE_URL}grid.json`)
        .then((r) => {
          if (!r.ok) throw new Error(`grid fetch failed: ${r.status}`)
          return r.json()
        })
        .then((data) => !cancelled && setGrid(data))
        .catch(() => {
          if (!cancelled) retryTimer = setTimeout(loadGrid, 1500)
        })
    }

    loadGrid()
    return () => {
      cancelled = true
      clearTimeout(retryTimer)
    }
  }, [])

  useEffect(() => {
    let cancelled = false
    let retryTimer

    function connect() {
      const ws = new WebSocket(`${WS_BASE}/ws/state`)
      wsRef.current = ws

      ws.onopen = () => !cancelled && setConnected(true)
      ws.onclose = () => {
        if (cancelled) return
        setConnected(false)
        retryTimer = setTimeout(connect, 1500)
      }
      ws.onerror = () => ws.close()
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data)

        // Real movement trails: each robot's actual last hop (previous
        // tick's position -> this tick's), not a fabricated/simulated path
        // â€” only recorded when the position genuinely changed.
        const newTrails = {}
        data.robots.forEach((r) => {
          const prev = prevPositionsRef.current[r.id]
          if (prev && (prev[0] !== r.position[0] || prev[1] !== r.position[1])) {
            newTrails[r.id] = { from: prev, to: r.position }
          }
          prevPositionsRef.current[r.id] = r.position
        })
        setTrails(newTrails)

        setState(data)
        setHistory((prev) => {
          const next = [
            ...prev,
            {
              t: data.t,
              tasksCompleted: data.metrics.tasks_completed,
              throughput: data.metrics.throughput_per_step,
            },
          ]
          return next.slice(-60)
        })
      }
    }

    connect()
    return () => {
      cancelled = true
      clearTimeout(retryTimer)
      wsRef.current?.close()
    }
  }, [])

  const reset = () => fetch(`${API_BASE}/api/reset`, { method: 'POST' })

  return { grid, state, connected, history, trails, reset, apiBase: API_BASE }
}

