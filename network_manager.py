# network_manager.py
import socket
import threading
import json
import time
from config import SYSTEM_CONFIG

class ExamServer:
    """Server for admin control"""
    
    def __init__(self, host='0.0.0.0', port=None):
        self.host = host
        self.port = port or SYSTEM_CONFIG['SERVER_PORT']
        self.server_socket = None
        self.clients = {}
        self.is_running = False
        self.accept_thread = None
    
    def start(self):
        """Start the server"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(50)
            
            self.is_running = True
            
            from utils import get_local_ip
            ip = get_local_ip()
            
            print(f"✅ Server started on {ip}:{self.port}")
            print(f"📡 Students should connect to: {ip}:{self.port}")
            
            # Start accepting clients
            self.accept_thread = threading.Thread(target=self._accept_clients, 
                                                  daemon=True)
            self.accept_thread.start()
            
            return True
        
        except Exception as e:
            print(f"❌ Server start failed: {e}")
            return False
    
    def stop(self):
        """Stop the server"""
        self.is_running = False
        
        # Close all client connections
        for client_id in list(self.clients.keys()):
            self.disconnect_client(client_id)
        
        # Close server socket
        if self.server_socket:
            self.server_socket.close()
        
        print("🛑 Server stopped")
    
    def _accept_clients(self):
        """Accept incoming client connections"""
        while self.is_running:
            try:
                client_socket, address = self.server_socket.accept()
                
                # Handle client in separate thread
                threading.Thread(target=self._handle_client, 
                               args=(client_socket, address),
                               daemon=True).start()
            
            except Exception as e:
                if self.is_running:
                    print(f"Accept error: {e}")
    
    def _handle_client(self, client_socket, address):
        """Handle individual client"""
        client_id = None
        
        try:
            # Receive client info
            data = client_socket.recv(SYSTEM_CONFIG['BUFFER_SIZE'])
            if not data:
                return
            
            client_info = json.loads(data.decode('utf-8'))
            client_id = client_info.get('student_id', f"unknown_{len(self.clients)}")
            
            # Store client
            self.clients[client_id] = {
                'socket': client_socket,
                'address': address,
                'info': client_info,
                'connected_at': time.time()
            }
            
            print(f"✅ Client connected: {client_id} from {address}")
            
            # Send acknowledgment
            self._send_to_client(client_id, {
                'type': 'connected',
                'message': 'Connected to exam server'
            })
            
            # Listen for messages from client
            while self.is_running:
                data = client_socket.recv(SYSTEM_CONFIG['BUFFER_SIZE'])
                if not data:
                    break
                
                message = json.loads(data.decode('utf-8'))
                self._process_client_message(client_id, message)
        
        except Exception as e:
            print(f"Client handler error: {e}")
        
        finally:
            if client_id and client_id in self.clients:
                del self.clients[client_id]
                print(f"❌ Client disconnected: {client_id}")
    
    def _process_client_message(self, client_id, message):
        """Process message from client"""
        msg_type = message.get('type')
        
        if msg_type == 'heartbeat':
            self._send_to_client(client_id, {'type': 'heartbeat_ack'})
        
        elif msg_type == 'violation':
            print(f"⚠️ Violation from {client_id}: {message.get('details')}")
        
        elif msg_type == 'exam_ended':
            print(f"✅ Exam ended for {client_id}: {message.get('reason')}")
    
    def _send_to_client(self, client_id, message):
        """Send message to specific client"""
        if client_id not in self.clients:
            return False
        
        try:
            data = json.dumps(message).encode('utf-8')
            self.clients[client_id]['socket'].sendall(data)
            return True
        except Exception as e:
            print(f"Send error to {client_id}: {e}")
            return False
    
    def broadcast_command(self, command, data=None):
        """Broadcast command to all clients"""
        message = {
            'type': 'command',
            'command': command,
            'data': data,
            'timestamp': time.time()
        }
        
        for client_id in list(self.clients.keys()):
            self._send_to_client(client_id, message)
    
    def start_exam_all(self):
        """Start exam on all connected clients"""
        self.broadcast_command('start_exam')
        print(f"📢 START EXAM broadcast to {len(self.clients)} clients")
    
    def end_exam_all(self):
        """End exam on all connected clients"""
        self.broadcast_command('end_exam')
        print(f"📢 END EXAM broadcast to {len(self.clients)} clients")
    
    def disconnect_client(self, client_id):
        """Disconnect specific client"""
        if client_id in self.clients:
            try:
                self.clients[client_id]['socket'].close()
            except:
                pass
            del self.clients[client_id]
    
    def get_connected_clients(self):
        """Get list of connected clients"""
        return [
            {
                'id': cid,
                'address': info['address'],
                'connected_time': time.time() - info['connected_at']
            }
            for cid, info in self.clients.items()
        ]


class ExamClient:
    """Client for student connection"""
    
    def __init__(self, server_ip, student_id, port=None):
        self.server_ip = server_ip
        self.port = port or SYSTEM_CONFIG['SERVER_PORT']
        self.student_id = student_id
        self.socket = None
        self.is_connected = False
        self.listener_thread = None
        self.on_command = None  # Callback for commands
    
    def connect(self):
        """Connect to server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.server_ip, self.port))
            
            # Send client info
            client_info = {
                'student_id': self.student_id,
                'hostname': socket.gethostname()
            }
            
            self.socket.sendall(json.dumps(client_info).encode('utf-8'))
            
            self.is_connected = True
            
            # Start listening for commands
            self.listener_thread = threading.Thread(target=self._listen_for_commands,
                                                    daemon=True)
            self.listener_thread.start()
            
            print(f"✅ Connected to server at {self.server_ip}:{self.port}")
            return True
        
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from server"""
        self.is_connected = False
        
        if self.socket:
            self.socket.close()
        
        print("🔌 Disconnected from server")
    
    def _listen_for_commands(self):
        """Listen for commands from server"""
        while self.is_connected:
            try:
                data = self.socket.recv(SYSTEM_CONFIG['BUFFER_SIZE'])
                if not data:
                    break
                
                message = json.loads(data.decode('utf-8'))
                self._handle_server_message(message)
            
            except Exception as e:
                if self.is_connected:
                    print(f"Listen error: {e}")
                break
    
    def _handle_server_message(self, message):
        """Handle message from server"""
        msg_type = message.get('type')
        
        if msg_type == 'command' and self.on_command:
            command = message.get('command')
            data = message.get('data')
            self.on_command(command, data)
        
        elif msg_type == 'connected':
            print(f"✅ {message.get('message')}")
    
    def send_violation(self, violation_type, details):
        """Send violation to server"""
        self._send_message({
            'type': 'violation',
            'violation_type': violation_type,
            'details': details,
            'timestamp': time.time()
        })
    
    def send_exam_ended(self, reason):
        """Notify server that exam ended"""
        self._send_message({
            'type': 'exam_ended',
            'reason': reason,
            'timestamp': time.time()
        })
    
    def _send_message(self, message):
        """Send message to server"""
        if not self.is_connected:
            return False
        
        try:
            data = json.dumps(message).encode('utf-8')
            self.socket.sendall(data)
            return True
        except Exception as e:
            print(f"Send error: {e}")
            return False