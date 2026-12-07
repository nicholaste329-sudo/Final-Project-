# Battleship: Fleet Command

## Demo
Demo Video:(https://drive.google.com/file/d/1Sr8skl_a6Sc4jk3U66BMl60cDL-KG_kW/view?usp=sharing)

## GitHub Repository
GitHub Repo: https://github.com/nicholaste329-sudo/Final-Project-.git

## Description
Battleship: Fleet Command is a graphical Battleship game written in Python with Pygame. The player clicks squares on the enemy board to find and sink a computer opponent's hidden fleet, while the CPU fires back at the player's ships. It combines interactive game design, visual feedback, and sound, which makes it relevant to digital arts and media.

The game has a title screen and an 8x8 board for each side. Each side has four ships of different lengths, placed randomly without overlapping. Hits and misses are shown with colored markers, on-screen messages say whether each shot was a miss, a hit, or a sunk ship, and a game-over screen lets the player click to play again. The sound effects (miss, hit, sunk, win, lose) are generated in code using Python's `math` and `array` modules and played with `pygame.mixer`, so no audio files are needed.

The CPU is deliberately easy. It fires at random squares and, most of the time, aims at open water on purpose. The player also gets another shot after every hit. I chose this because the proposal feedback suggested keeping the CPU simple, and it makes the game friendly for new players.

## How to Run
1. Install the library: `pip install -r requirements.txt`
2. Run the game from the repository root: `python src/project.py`
3. Click squares on the enemy board (on the right) to fire. Press `Esc` to quit.

## Files
- `src/project.py`: the whole game. Functions place the ships, handle each shot, check for a win, build the sounds, and draw the boards. The game loop and turn logic are in `main()`.
- `requirements.txt`: the third-party library needed (`pygame-ce`).
- `proposal.md`: my original project proposal.

## Design Considerations
Keeping the ship and shot logic in small separate functions made the game easier to test and debug. Sounds are generated in code so the project works without extra downloads. The CPU difficulty is one number in the code (0.6, the chance it aims at open water), so it is easy to make the game harder or easier.

## Future Improvements
- A smarter CPU that remembers hits and searches the squares next to them, as described in the proposal.
- Letting the player place their own ships.
- Difficulty levels, animations, and background music.