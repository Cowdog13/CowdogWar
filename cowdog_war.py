import random
import time
from enum import Enum
from typing import List, Dict, Optional
import threading

class CardType(Enum):
    BASIC = "basic"
    BOOST = "boost"
    STEAL = "steal"
    COIN_FLIP = "coin_flip"
    DEBUFF = "debuff"

class Card:
    def __init__(self, card_type: CardType, base_value: int, name: str = ""):
        self.card_type = card_type
        self.base_value = base_value
        self.name = name or f"{card_type.value.title()} {base_value}"
    
    def __str__(self):
        return f"[{self.name}]"

class Player:
    def __init__(self, name: str):
        self.name = name
        self.deck: List[Card] = []
        self.won_cards: List[Card] = []
        self.boost_next = 0
        self.is_eliminated = False
    
    def has_cards(self) -> bool:
        return len(self.deck) > 0
    
    def draw_card(self) -> Optional[Card]:
        if self.deck:
            return self.deck.pop(0)
        return None
    
    def add_won_cards(self, cards: List[Card]):
        random.shuffle(cards)
        self.won_cards.extend(cards)
    
    def refill_deck(self):
        if not self.deck and self.won_cards:
            self.deck = self.won_cards
            self.won_cards = []
            random.shuffle(self.deck)

class CowdogWar:
    def __init__(self, player_names: List[str]):
        self.players = [Player(name) for name in player_names]
        self.round_num = 1
        self.game_over = False
        self.winner = None
        self.create_and_distribute_cards()
    
    def create_deck(self) -> List[Card]:
        deck = []
        
        # Basic cards (values 1-5, more common)
        for value in range(1, 6):
            for _ in range(4):
                deck.append(Card(CardType.BASIC, value, f"Basic {value}"))
        
        # Boost cards (increase next card value)
        for value in range(1, 4):
            for _ in range(2):
                deck.append(Card(CardType.BOOST, value, f"Boost +{value}"))
        
        # Steal cards (take top card from each player)
        for value in range(2, 5):
            deck.append(Card(CardType.STEAL, value, f"Steal {value}"))
        
        # Coin flip cards
        for value in range(1, 4):
            deck.append(Card(CardType.COIN_FLIP, value, f"Flip {value}"))
        
        # Debuff cards (reduce other cards)
        for value in range(1, 3):
            deck.append(Card(CardType.DEBUFF, value, f"Debuff -{value}"))
        
        return deck
    
    def create_and_distribute_cards(self):
        full_deck = self.create_deck()
        random.shuffle(full_deck)
        
        # Distribute cards evenly
        cards_per_player = len(full_deck) // len(self.players)
        for i, player in enumerate(self.players):
            start_idx = i * cards_per_player
            end_idx = start_idx + cards_per_player
            player.deck = full_deck[start_idx:end_idx]
    
    def calculate_card_value(self, card: Card, player: Player) -> int:
        value = card.base_value
        
        if card.card_type == CardType.COIN_FLIP:
            if random.choice([True, False]):
                value += 3
                print(f"  {player.name}'s coin flip: HEADS! +3 bonus")
            else:
                print(f"  {player.name}'s coin flip: TAILS")
        
        if player.boost_next > 0:
            value += player.boost_next
            print(f"  {player.name} gets +{player.boost_next} boost!")
            player.boost_next = 0
        
        return value
    
    def apply_card_effects(self, played_cards: Dict[Player, Card]):
        # Apply boost effects for next round
        for player, card in played_cards.items():
            if card.card_type == CardType.BOOST:
                player.boost_next += card.base_value
                print(f"  {player.name} will get +{card.base_value} on next card!")
        
        # Apply steal effects
        for player, card in played_cards.items():
            if card.card_type == CardType.STEAL:
                stolen_cards = []
                for other_player in self.players:
                    if other_player != player and other_player.deck:
                        stolen_card = other_player.deck.pop(0)
                        stolen_cards.append(stolen_card)
                        print(f"  {player.name} steals {stolen_card} from {other_player.name}!")
                
                if stolen_cards:
                    player.add_won_cards(stolen_cards)
    
    def apply_debuff_effects(self, card_values: Dict[Player, int], played_cards: Dict[Player, Card]) -> Dict[Player, int]:
        debuff_amount = 0
        debuff_player = None
        
        for player, card in played_cards.items():
            if card.card_type == CardType.DEBUFF:
                debuff_amount = max(debuff_amount, card.base_value)
                debuff_player = player
        
        if debuff_amount > 0:
            print(f"  {debuff_player.name}'s debuff reduces all other cards by {debuff_amount}!")
            for player in card_values:
                if player != debuff_player:
                    card_values[player] = max(0, card_values[player] - debuff_amount)
        
        return card_values
    
    def display_game_state(self):
        print("\n" + "="*60)
        print(f"COWDOG WAR - Round {self.round_num}")
        print("="*60)
        
        active_players = [p for p in self.players if not p.is_eliminated]
        for player in active_players:
            total_cards = len(player.deck) + len(player.won_cards)
            boost_info = f" (Next +{player.boost_next})" if player.boost_next > 0 else ""
            print(f"{player.name}: {len(player.deck)} deck, {len(player.won_cards)} won{boost_info}")
        
        print("-" * 60)
    
    def display_round_result(self, played_cards: Dict[Player, Card], card_values: Dict[Player, int], winners: List[Player]):
        print("\nCards played:")
        for player, card in played_cards.items():
            value = card_values[player]
            print(f"  {player.name}: {card} = {value}")
        
        if len(winners) == 1:
            winner = winners[0]
            total_won = len(list(played_cards.values()))
            print(f"\n>>> {winner.name} wins with {card_values[winner]}! Takes {total_won} cards.")
        else:
            winner_names = [w.name for w in winners]
            print(f"\n=== TIE between {', '.join(winner_names)}! Cards go to discard.")
    
    def play_round(self):
        active_players = [p for p in self.players if not p.is_eliminated]
        
        if len(active_players) <= 1:
            self.game_over = True
            if active_players:
                self.winner = active_players[0]
            return
        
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
            for player in newly_eliminated:
                print(f"XXX {player.name} is eliminated!")
            active_players = [p for p in active_players if not p.is_eliminated]
        
        if len(active_players) <= 1:
            self.game_over = True
            if active_players:
                self.winner = active_players[0]
            return
        
        # Play cards
        played_cards = {}
        card_values = {}
        
        for player in active_players:
            card = player.draw_card()
            if card:
                played_cards[player] = card
                card_values[player] = self.calculate_card_value(card, player)
        
        # Apply special effects
        self.apply_card_effects(played_cards)
        card_values = self.apply_debuff_effects(card_values, played_cards)
        
        # Determine winners
        max_value = max(card_values.values()) if card_values else 0
        winners = [player for player, value in card_values.items() if value == max_value]
        
        self.display_round_result(played_cards, card_values, winners)
        
        # Award cards
        if len(winners) == 1:
            winner = winners[0]
            all_played_cards = list(played_cards.values())
            winner.add_won_cards(all_played_cards)
        
        self.round_num += 1
    
    def play_game(self):
        print("*** Welcome to COWDOG WAR! ***")
        print("Game starting in 3 seconds...")
        time.sleep(3)
        
        while not self.game_over:
            self.display_game_state()
            self.play_round()
            
            if not self.game_over:
                print("\nNext round in 8 seconds...")
                time.sleep(8)
        
        if self.winner:
            print(f"\n*** GAME OVER! {self.winner.name} wins COWDOG WAR! ***")
        else:
            print("\n*** Game ended with no winner! ***")

def main():
    print("*** COWDOG WAR Setup ***")
    
    # Get number of players
    while True:
        try:
            num_players = int(input("Enter number of players (2-6): "))
            if 2 <= num_players <= 6:
                break
            else:
                print("Please enter a number between 2 and 6.")
        except ValueError:
            print("Please enter a valid number.")
    
    # Get player names
    player_names = []
    for i in range(num_players):
        name = input(f"Enter name for player {i + 1}: ").strip()
        if not name:
            name = f"Player {i + 1}"
        player_names.append(name)
    
    # Start game
    game = CowdogWar(player_names)
    game.play_game()

if __name__ == "__main__":
    main()