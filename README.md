# CowdogWar - Multiplayer Card Game

A multiplayer card game based on War with special card types and network play support.

## Game Rules

Players each get a deck of cards and flip one card at a time simultaneously. The highest value wins all played cards. Last player with cards wins!

### Card Types
- **Basic Cards** (1-5): Standard value cards
- **Boost Cards** (+1, +2, +3): Add bonus to your NEXT card played
- **Steal Cards** (2-4): Take the top card from each other player's deck
- **Coin Flip Cards** (1-3): Flip a coin, gain +3 if heads
- **Debuff Cards** (-1, -2): Reduce all other players' card values

## How to Play

### Single Player (Local Multiplayer)
```bash
python cowdog_war.py
```
Enter number of players (2-6) and names. Game plays automatically with 8-second rounds.

### Network Multiplayer

#### Host a Game (Server)
```bash
python network_server.py [port]
```
Default port is 8888. Share your IP address with other players.

#### Join a Game (Client)
```bash
python network_client.py
```
Enter the host's IP address and port when prompted.

### Network Play Instructions
1. **Host starts server**: Run `network_server.py`
2. **Players connect**: Run `network_client.py` and enter server IP
3. **Lobby**: Players type `ready` when ready to play
4. **Game starts**: When all players are ready (minimum 2)
5. **Chat**: Type `chat <message>` to chat with other players

## Network Requirements

- **Free**: Uses Python's built-in socket library
- **Port forwarding**: Host may need to forward the chosen port (default 8888)
- **Firewall**: Allow Python through firewall for hosting
- **Internet play**: Works over internet with proper port forwarding

## Files

- `cowdog_war.py` - Original single-player game
- `network_server.py` - Game server for hosting
- `network_client.py` - Client for joining games
- `README.md` - This file

## Features

✅ Real-time multiplayer over internet
✅ Lobby system with ready status
✅ In-game chat
✅ Automatic reconnection handling
✅ ASCII text display
✅ All special card effects work in multiplayer
✅ Spectator-friendly game state display