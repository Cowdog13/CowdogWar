import socket
import threading
import json
import time
from typing import Dict, List, Optional
from cowdog_war import CowdogWar, Player, Card, CardType

class NetworkPlayer:
    def __init__(self, name: str, conn: socket.socket, addr):
        self.name = name
        self.connection = conn
        self.address = addr
        self.ready = False

class GameServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 8888):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        self.players: List[NetworkPlayer] = []
        self.game: Optional[CowdogWar] = None
        self.max_players = 6
        self.game_started = False
        self.running = True
    
    def start_server(self):
        try:
            self.socket.bind((self.host, self.port))
            self.socket.listen(self.max_players)
            print(f"*** COWDOG WAR Server started on {self.host}:{self.port} ***")
            print(f"Players can connect using this IP address")
            print("Waiting for players to join...")
            
            while self.running and len(self.players) < self.max_players:
                try:
                    conn, addr = self.socket.accept()
                    thread = threading.Thread(target=self.handle_client, args=(conn, addr))
                    thread.daemon = True
                    thread.start()
                except socket.error:
                    break
                    
        except Exception as e:
            print(f"Server error: {e}")
        finally:
            self.cleanup()
    
    def handle_client(self, conn: socket.socket, addr):
        try:
            # Get player name
            self.send_message(conn, {"type": "request_name"})
            response = self.receive_message(conn)
            
            if not response or response.get("type") != "player_name":
                conn.close()
                return
            
            player_name = response.get("name", f"Player{len(self.players)+1}")
            player = NetworkPlayer(player_name, conn, addr)
            
            self.players.append(player)
            print(f"{player_name} joined from {addr[0]}:{addr[1]} ({len(self.players)}/{self.max_players})")
            
            # Notify all players of current lobby state
            self.broadcast_lobby_update()
            
            # Handle client messages
            while self.running:
                message = self.receive_message(conn)
                if not message:
                    break
                
                self.handle_message(player, message)
                
        except Exception as e:
            print(f"Client handler error: {e}")
        finally:
            self.remove_player(player)
            conn.close()
    
    def handle_message(self, player: NetworkPlayer, message: Dict):
        msg_type = message.get("type")
        
        if msg_type == "ready":
            player.ready = message.get("ready", False)
            self.broadcast_lobby_update()
            self.check_start_game()
        
        elif msg_type == "chat":
            chat_msg = {
                "type": "chat",
                "player": player.name,
                "message": message.get("message", "")
            }
            self.broadcast_message(chat_msg)
    
    def check_start_game(self):
        if (len(self.players) >= 2 and 
            all(p.ready for p in self.players) and 
            not self.game_started):
            
            self.start_game()
    
    def start_game(self):
        self.game_started = True
        player_names = [p.name for p in self.players]
        
        print(f"Starting game with {len(player_names)} players: {', '.join(player_names)}")
        
        # Create game instance
        self.game = CowdogWar(player_names)
        
        # Notify clients game is starting
        self.broadcast_message({"type": "game_start"})
        
        # Run game loop
        threading.Thread(target=self.run_game_loop, daemon=True).start()
    
    def run_game_loop(self):
        print("*** COWDOG WAR Game Starting! ***")
        time.sleep(3)
        
        while not self.game.game_over and self.running:
            # Send game state to all players
            game_state = self.get_game_state()
            self.broadcast_message({
                "type": "game_state",
                "state": game_state
            })
            
            # Play round
            round_result = self.play_network_round()
            if round_result:
                # Send round results
                self.broadcast_message({
                    "type": "round_result",
                    "result": round_result
                })
            
            if not self.game.game_over:
                time.sleep(8)  # 8 seconds between rounds
        
        # Game over
        if self.game.winner:
            self.broadcast_message({
                "type": "game_over",
                "winner": self.game.winner.name
            })
            print(f"*** GAME OVER! {self.game.winner.name} wins! ***")
        
        # Reset for new game
        self.reset_game()
    
    def play_network_round(self):
        active_players = [p for p in self.game.players if not p.is_eliminated]
        
        if len(active_players) <= 1:
            self.game.game_over = True
            if active_players:
                self.game.winner = active_players[0]
            return None
        
        # Refill decks if needed
        for player in active_players:
            player.refill_deck()
        
        # Check for eliminated players
        newly_eliminated = []
        for player in active_players:
            if not player.has_cards():
                player.is_eliminated = True
                newly_eliminated.append(player)
        
        if newly_eliminated:
            active_players = [p for p in active_players if not p.is_eliminated]
        
        if len(active_players) <= 1:
            self.game.game_over = True
            if active_players:
                self.game.winner = active_players[0]
            return None
        
        # Play cards
        played_cards = {}
        card_values = {}
        
        for player in active_players:
            card = player.draw_card()
            if card:
                played_cards[player] = card
                card_values[player] = self.game.calculate_card_value(card, player)
        
        # Apply special effects
        self.game.apply_card_effects(played_cards)
        card_values = self.game.apply_debuff_effects(card_values, played_cards)
        
        # Determine winners
        max_value = max(card_values.values()) if card_values else 0
        winners = [player for player, value in card_values.items() if value == max_value]
        
        # Award cards
        if len(winners) == 1:
            winner = winners[0]
            all_played_cards = list(played_cards.values())
            winner.add_won_cards(all_played_cards)
        
        self.game.round_num += 1
        
        # Return round result
        return {
            "round_num": self.game.round_num - 1,
            "played_cards": {p.name: {"name": c.name, "value": card_values[p]} 
                           for p, c in played_cards.items()},
            "winners": [w.name for w in winners],
            "eliminated": [p.name for p in newly_eliminated]
        }
    
    def get_game_state(self):
        if not self.game:
            return {}
        
        return {
            "round_num": self.game.round_num,
            "players": [
                {
                    "name": p.name,
                    "deck_size": len(p.deck),
                    "won_size": len(p.won_cards),
                    "boost_next": p.boost_next,
                    "eliminated": p.is_eliminated
                }
                for p in self.game.players
            ]
        }
    
    def broadcast_lobby_update(self):
        lobby_state = {
            "type": "lobby_update",
            "players": [
                {"name": p.name, "ready": p.ready}
                for p in self.players
            ],
            "can_start": len(self.players) >= 2 and all(p.ready for p in self.players)
        }
        self.broadcast_message(lobby_state)
    
    def broadcast_message(self, message: Dict):
        for player in self.players[:]:  # Copy list to avoid modification during iteration
            try:
                self.send_message(player.connection, message)
            except:
                self.remove_player(player)
    
    def send_message(self, conn: socket.socket, message: Dict):
        try:
            data = json.dumps(message).encode('utf-8')
            length = len(data).to_bytes(4, byteorder='big')
            conn.send(length + data)
        except:
            raise
    
    def receive_message(self, conn: socket.socket) -> Optional[Dict]:
        try:
            # Receive message length
            length_data = conn.recv(4)
            if not length_data:
                return None
            
            length = int.from_bytes(length_data, byteorder='big')
            
            # Receive message data
            data = b''
            while len(data) < length:
                chunk = conn.recv(length - len(data))
                if not chunk:
                    return None
                data += chunk
            
            return json.loads(data.decode('utf-8'))
        except:
            return None
    
    def remove_player(self, player: NetworkPlayer):
        if player in self.players:
            self.players.remove(player)
            print(f"{player.name} disconnected")
            self.broadcast_lobby_update()
    
    def reset_game(self):
        self.game_started = False
        self.game = None
        for player in self.players:
            player.ready = False
        self.broadcast_lobby_update()
    
    def cleanup(self):
        self.running = False
        for player in self.players:
            try:
                player.connection.close()
            except:
                pass
        self.socket.close()

if __name__ == "__main__":
    import sys
    
    port = 8888
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number, using default 8888")
    
    server = GameServer(port=port)
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.cleanup()