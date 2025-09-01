import socket
import json
import threading
import time
from typing import Dict, Optional

class GameClient:
    def __init__(self):
        self.socket = None
        self.connected = False
        self.player_name = ""
        self.ready = False
        self.in_lobby = True
        self.game_state = {}
        self.running = True
    
    def connect_to_server(self, host: str, port: int, player_name: str):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.connected = True
            self.player_name = player_name
            
            print(f"Connected to server at {host}:{port}")
            
            # Start message handler thread
            threading.Thread(target=self.message_handler, daemon=True).start()
            
            return True
            
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    def message_handler(self):
        while self.connected and self.running:
            try:
                message = self.receive_message()
                if not message:
                    break
                
                self.handle_message(message)
                
            except Exception as e:
                print(f"Message handler error: {e}")
                break
        
        self.connected = False
    
    def handle_message(self, message: Dict):
        msg_type = message.get("type")
        
        if msg_type == "request_name":
            self.send_message({
                "type": "player_name",
                "name": self.player_name
            })
        
        elif msg_type == "lobby_update":
            self.display_lobby(message)
        
        elif msg_type == "chat":
            player = message.get("player", "Unknown")
            msg = message.get("message", "")
            print(f"[{player}]: {msg}")
        
        elif msg_type == "game_start":
            self.in_lobby = False
            print("\n*** GAME STARTING! ***")
            print("Get ready for COWDOG WAR!")
        
        elif msg_type == "game_state":
            self.game_state = message.get("state", {})
            self.display_game_state()
        
        elif msg_type == "round_result":
            self.display_round_result(message.get("result", {}))
        
        elif msg_type == "game_over":
            winner = message.get("winner", "Unknown")
            print(f"\n*** GAME OVER! ***")
            print(f"🏆 {winner} wins COWDOG WAR! 🏆")
            self.in_lobby = True
    
    def display_lobby(self, lobby_data):
        players = lobby_data.get("players", [])
        can_start = lobby_data.get("can_start", False)
        
        print("\n" + "="*50)
        print("COWDOG WAR - LOBBY")
        print("="*50)
        
        for player in players:
            name = player.get("name", "Unknown")
            ready_status = "READY" if player.get("ready", False) else "NOT READY"
            marker = ">>> " if name == self.player_name else "    "
            print(f"{marker}{name}: {ready_status}")
        
        print("-"*50)
        if can_start:
            print("All players ready! Game will start soon...")
        else:
            print("Waiting for all players to be ready...")
            if not self.ready:
                print("Type 'ready' to mark yourself as ready")
        
        print("Commands: 'ready' to toggle ready, 'chat <message>' to chat")
        print("-"*50)
    
    def display_game_state(self):
        if not self.game_state:
            return
        
        round_num = self.game_state.get("round_num", 0)
        players = self.game_state.get("players", [])
        
        print(f"\n{'='*60}")
        print(f"COWDOG WAR - Round {round_num}")
        print(f"{'='*60}")
        
        for player in players:
            name = player.get("name", "Unknown")
            deck_size = player.get("deck_size", 0)
            won_size = player.get("won_size", 0)
            boost_next = player.get("boost_next", 0)
            eliminated = player.get("eliminated", False)
            
            if eliminated:
                status = "ELIMINATED"
            else:
                status = f"{deck_size} deck, {won_size} won"
                if boost_next > 0:
                    status += f" (Next +{boost_next})"
            
            marker = ">>> " if name == self.player_name else "    "
            print(f"{marker}{name}: {status}")
        
        print("-" * 60)
    
    def display_round_result(self, result):
        if not result:
            return
        
        round_num = result.get("round_num", 0)
        played_cards = result.get("played_cards", {})
        winners = result.get("winners", [])
        eliminated = result.get("eliminated", [])
        
        print(f"\nRound {round_num} Results:")
        print("Cards played:")
        
        for player_name, card_info in played_cards.items():
            card_name = card_info.get("name", "Unknown Card")
            value = card_info.get("value", 0)
            marker = ">>> " if player_name == self.player_name else "    "
            print(f"{marker}{player_name}: {card_name} = {value}")
        
        if len(winners) == 1:
            winner = winners[0]
            total_cards = len(played_cards)
            print(f"\n🏆 {winner} wins this round! Takes {total_cards} cards.")
        elif len(winners) > 1:
            print(f"\n🤝 TIE between {', '.join(winners)}! Cards discarded.")
        
        if eliminated:
            for player in eliminated:
                print(f"💀 {player} is eliminated!")
        
        if not eliminated and len(winners) > 0:
            print("\nNext round in 8 seconds...")
    
    def send_message(self, message: Dict):
        try:
            if not self.connected:
                return False
            
            data = json.dumps(message).encode('utf-8')
            length = len(data).to_bytes(4, byteorder='big')
            self.socket.send(length + data)
            return True
        except:
            self.connected = False
            return False
    
    def receive_message(self) -> Optional[Dict]:
        try:
            # Receive message length
            length_data = self.socket.recv(4)
            if not length_data:
                return None
            
            length = int.from_bytes(length_data, byteorder='big')
            
            # Receive message data
            data = b''
            while len(data) < length:
                chunk = self.socket.recv(length - len(data))
                if not chunk:
                    return None
                data += chunk
            
            return json.loads(data.decode('utf-8'))
        except:
            return None
    
    def toggle_ready(self):
        self.ready = not self.ready
        self.send_message({
            "type": "ready",
            "ready": self.ready
        })
        print(f"You are now {'READY' if self.ready else 'NOT READY'}")
    
    def send_chat(self, message: str):
        self.send_message({
            "type": "chat",
            "message": message
        })
    
    def run_client_interface(self):
        print(f"\nWelcome {self.player_name}!")
        print("Available commands:")
        print("  'ready' - Toggle ready status")
        print("  'chat <message>' - Send chat message")
        print("  'quit' - Leave the game")
        print()
        
        while self.connected and self.running:
            try:
                user_input = input().strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() == "quit":
                    break
                elif user_input.lower() == "ready" and self.in_lobby:
                    self.toggle_ready()
                elif user_input.lower().startswith("chat "):
                    message = user_input[5:]  # Remove "chat " prefix
                    if message:
                        self.send_chat(message)
                else:
                    if self.in_lobby:
                        print("Unknown command. Use 'ready', 'chat <message>', or 'quit'")
                    # During game, just ignore input (game is automatic)
                    
            except KeyboardInterrupt:
                break
            except EOFError:
                break
        
        self.disconnect()
    
    def disconnect(self):
        self.running = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.connected = False
        print("Disconnected from server")

def main():
    print("*** COWDOG WAR - Multiplayer Client ***")
    
    # Get connection details
    player_name = input("Enter your player name: ").strip()
    if not player_name:
        player_name = f"Player{int(time.time()) % 1000}"
    
    host = input("Enter server IP address (or press Enter for localhost): ").strip()
    if not host:
        host = "localhost"
    
    port_str = input("Enter server port (or press Enter for 8888): ").strip()
    try:
        port = int(port_str) if port_str else 8888
    except ValueError:
        port = 8888
    
    # Create and connect client
    client = GameClient()
    
    if client.connect_to_server(host, port, player_name):
        try:
            client.run_client_interface()
        except KeyboardInterrupt:
            print("\nQuitting...")
    else:
        print("Failed to connect to server")

if __name__ == "__main__":
    main()