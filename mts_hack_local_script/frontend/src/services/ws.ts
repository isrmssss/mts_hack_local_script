export interface WebSocketMessage {
  type: 'text' | 'code' | 'question' | 'status' | 'error';
  data: unknown;
  timestamp: string;
}

export interface WsClient {
  connect: (sessionId: string) => void;
  disconnect: () => void;
  send: (message: unknown) => void;
  onMessage: (callback: (message: WebSocketMessage) => void) => void;
  onError: (callback: (error: unknown) => void) => void;
  onClose: (callback: () => void) => void;
}

export function createWsClient(url: string): WsClient {
  let ws: WebSocket | null = null;
  let messageHandlers: ((message: WebSocketMessage) => void)[] = [];
  let errorHandlers: ((error: unknown) => void)[] = [];
  let closeHandlers: (() => void)[] = [];

  return {
    connect(sessionId: string) {
      if (ws) {
        ws.close();
      }
      ws = new WebSocket(`${url}/ws/chat/${sessionId}`);
      
      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          messageHandlers.forEach(handler => handler(message));
        } catch (err) {
          console.error('Failed to parse WS message:', err);
        }
      };

      ws.onerror = (error) => {
        errorHandlers.forEach(handler => handler(error));
      };

      ws.onclose = () => {
        closeHandlers.forEach(handler => handler());
      };
    },

    disconnect() {
      if (ws) {
        ws.close();
        ws = null;
      }
    },

    send(message: unknown) {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify(message));
      }
    },

    onMessage(callback: (message: WebSocketMessage) => void) {
      messageHandlers.push(callback);
    },

    onError(callback: (error: unknown) => void) {
      errorHandlers.push(callback);
    },

    onClose(callback: () => void) {
      closeHandlers.push(callback);
    }
  };
}

export default createWsClient;