import { useEffect, useRef, useCallback } from 'react';
import { useChatStore } from '../store/chatStore';
import { WebSocketEvent, Question } from '../types/chat';

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';
const RECONNECT_DELAY_MS = 1000;
const MAX_RECONNECT_ATTEMPTS = 5;

export const useWebSocket = () => {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const sessionIdRef = useRef<string | null>(null);
  
  const { 
    addMessage, 
    updateLastMessage, 
    setLoading, 
    setQuestion, 
    setStatus
  } = useChatStore();

  const connect = useCallback((_sessionId: string, force = false) => {
    if (wsRef.current?.readyState === WebSocket.OPEN && !force) {
      console.log('WebSocket already connected');
      return;
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    sessionIdRef.current = _sessionId;
    console.log('Attempting to connect WebSocket to session:', _sessionId);

    const ws = new WebSocket(`${WS_URL}/ws/chat/${_sessionId}`);
    let connectTimeout: NodeJS.Timeout;

    ws.onopen = () => {
      console.log('WebSocket connected');
      reconnectAttemptsRef.current = 0;
      setStatus('Connected');
      clearTimeout(connectTimeout);
    };

    ws.onmessage = (event) => {
      try {
        const wsEvent: WebSocketEvent = JSON.parse(event.data);
        
        switch (wsEvent.type) {
          case 'text':
            addMessage({
              id: crypto.randomUUID(),
              role: 'assistant',
              content: (wsEvent.data as { content?: string }).content || '',
              timestamp: new Date().toISOString(),
            });
            break;
            
          case 'code':
            updateLastMessage('', (wsEvent.data as { code?: string }).code);
            break;
            
          case 'question':
            setQuestion(wsEvent.data as Question);
            break;
            
          case 'status':
            setStatus((wsEvent.data as { phase?: string }).phase || '');
            break;
            
          case 'error':
            const errorMsg = (wsEvent.data as { message?: string }).message || 'Unknown error';
            setStatus(`Error: ${errorMsg}`);
            setLoading(false);
            console.error('WebSocket error message:', errorMsg);
            break;
        }
      } catch (err) {
        console.error('Failed to parse WebSocket message:', err);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setStatus('WebSocket error');
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      wsRef.current = null;
      
      if (reconnectAttemptsRef.current < MAX_RECONNECT_ATTEMPTS) {
        const delayMs = RECONNECT_DELAY_MS * Math.pow(2, reconnectAttemptsRef.current);
        console.log(`Reconnecting in ${delayMs}ms (attempt ${reconnectAttemptsRef.current + 1}/${MAX_RECONNECT_ATTEMPTS})`);
        
        reconnectAttemptsRef.current += 1;
        reconnectTimeoutRef.current = setTimeout(() => {
          if (sessionIdRef.current) {
            connect(sessionIdRef.current, true);
          }
        }, delayMs);
      } else {
        console.error('Max reconnection attempts reached');
        setStatus('Connection lost - max reconnection attempts reached');
      }
    };

    connectTimeout = setTimeout(() => {
      if (ws.readyState === WebSocket.CONNECTING) {
        console.warn('WebSocket connection timeout');
        ws.close();
      }
    }, 10000);

    wsRef.current = ws;
  }, [addMessage, updateLastMessage, setLoading, setQuestion, setStatus]);

  const sendMessage = useCallback(async (sessionId: string, text: string) => {
    addMessage({
      id: crypto.randomUUID(),
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    });
    
    setLoading(true);
    setStatus('Sending...');
    
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      console.log('WebSocket not connected, attempting to connect...');
      connect(sessionId);
      
      await new Promise<void>((resolve) => {
        const checkInterval = setInterval(() => {
          if (wsRef.current?.readyState === WebSocket.OPEN) {
            clearInterval(checkInterval);
            resolve();
          }
        }, 100);
        
        setTimeout(() => {
          clearInterval(checkInterval);
          resolve();
        }, 3000);
      });
    }
    
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'message',
        data: { text }
      }));
    } else {
      console.error('Failed to establish WebSocket connection');
      setStatus('Failed to connect');
      setLoading(false);
    }
  }, [addMessage, setLoading, setStatus, connect]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    
    sessionIdRef.current = null;
    reconnectAttemptsRef.current = 0;
  }, []);

  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return {
    connect,
    sendMessage,
    disconnect,
  };
};

export default useWebSocket;