import { useEffect, useRef, useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'
const WS_BASE = API_BASE.replace(/^http/, 'ws')

export function useWarehouse() {
  const [grid, setGrid] = useState(null)
  const [state, setState] = useState(null)
  const [connected, setConnected] = useState(false)
  const [history, setHistory] = useState([])
  const wsRef = useRef(null)

  useEffect(() => {
    fetch(`${API_BASE}/api/grid`)
      .then((r) => r.json())
      .then(setGrid)
      .catch(() => {})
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

  return { grid, state, connected, history, reset, apiBase: API_BASE }
}
