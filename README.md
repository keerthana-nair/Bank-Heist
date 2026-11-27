# Bank Heist
Bank Heist is a 2D platformer game I built with Python and Pygame for my OCR A Level Computer Science NEA. 

NEA mark: 66/70 *(A*)*

**Its features include:**

- Three levels with obstacles, ladders and coins to collect on the way to the safe
- Adaptive difficulty: Levels 2 and 3 adjust the number of obstacles based on the player's performance in previous levels.
-  The option between single player and real-time co-operative multiplayer gameplay.
-  Score tracking through a locally hosted MySQL database, which allows for difficulty adjustments and to update the leaderboard.

The multiplayer feature uses a client-server architecture built with the Python *socket* and *json* libraries to synchronise the player movements in real time. The game uses the *mysql.connector* library to access the MySQL database and the *argon2* library to hash the account passwords.

## Controls
| Key | Action |
| --- | --- |
| Left and right arrows | Move left and right |
| Up arrow | Climb a ladder when next to it |
| Spacebar | Jump |

## Running the game locally

The game requires the source files and assets, Python 3 and a running MySQL instance.

Install the *pygame*, *socket*, *json*, *mysql.connector* and *argon2* libraries before creating a local MySQL database using the SQL script given in the BankHeistDB.txt file. Configure the game and server with your local database connection settings. 

For multiplayer, start the server in a seperate terminal and configure both clients to connect to it.

Use the command: *python server.py* (or *python3 server.py* / *py server.py* or equivalent command depending on how python is configured on your device)

Launch the main game from the project directory using this command: *python main.py*
