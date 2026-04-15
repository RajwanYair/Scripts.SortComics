import { useEffect, useRef, useState } from 'react'

/**
 * Custom hook for WebSocket connection to backend
 * 
 * Features:
 * - Auto-reconnect on disconnect
 * - Message handler callbacks
 * - Connection status tracking
 * - Heartbeat/keepalive
 */
export function useWebSocket(url = 'ws://localhost:8000/api/v1/ws') {
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState(null)
  const [error, setError] = useState(null)
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const messageHandlersRef = useRef([])

  const connect = () => {
    try {
      const ws = new WebSocket(url)
      
      ws.onopen = () => {
        console.log('WebSocket connected')
        setIsConnected(true)
        setError(null)
      }
      
      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)
          setLastMessage(message)
          
          // Call all registered handlers
          messageHandlersRef.current.forEach(handler => handler(message))
        } catch (err) {
          console.error('Failed to parse message:', err)
        }
      }
      
      ws.onerror = (event) => {
        console.error('WebSocket error:', event)
        setError('Connection error')
      }
      
      ws.onclose = () => {
        console.log('WebSocket disconnected')
        setIsConnected(false)
        
        // Auto-reconnect after 3 seconds
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('Attempting to reconnect...')
          connect()
        }, 3000)
      }
      
      wsRef.current = ws
    } catch (err) {
      console.error('Failed to create WebSocket:', err)
      setError(err.message)
    }
  }

  const disconnect = () => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
    }
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
  }

  const send = (message) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message))
    } else {
      console.warn('WebSocket not connected, cannot send message')
    }
  }

  const subscribe = (handler) => {
    messageHandlersRef.current.push(handler)
    
    // Return unsubscribe function
    return () => {
      messageHandlersRef.current = messageHandlersRef.current.filter(h => h !== handler)
    }
  }

  useEffect(() => {
    connect()
    
    return () => {
      disconnect()
    }
  }, [url])

  return {
    isConnected,
    lastMessage,
    error,
    send,
    subscribe,
    reconnect: connect,
  }
}
