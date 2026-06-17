"""
Course Number: ENGR 13300
Semester: Fall 2025

Description:
    Game view program for the Rail Route game. User selects a
    starting state and end state and clicks neighboring cells to 
    make it to their goal, hoping to not click on a closed cell. 

Assignment Information:
    Assignment:     18.3.2 Ind Proj
    Team ID:        LC1 - 23
    Author:         Marina Xanthopoulos, mxanthop@purdue.edu
    Date:           12/02/25

Contributors:

    My contributor(s) helped me:
    [ ] understand the assignment expectations without
        telling me how they will approach it.
    [ ] understand different ways to think about a solution
        without helping me plan my solution.
    [ ] think through the meaning of a specific error or
        bug present in my code without looking at my code.
    Note that if you helped somebody else with their code, you
    have to list that person as a contributor here as well.

Academic Integrity Statement:
    I have not used source code obtained from any unauthorized
    source, either modified or unmodified; nor have I provided
    another student access to my code.  The project I am
    submitting is my own original work.
"""
import sys
import random
import pygame as pg
import game_logic as gl

# Initialize layout variables for window and grid sizes
cell_width, cell_height = 70, 54
x_margin, y_margin = 16, 16
title_bar = 72
window_width = gl.cols * (cell_width + 2) + x_margin * 2
window_height = gl.rows * (cell_height + 2) + x_margin * 2 + title_bar

# Convert grid indices into pygame rectangles as gametile cells
def make_cell(row, col):
    # Make and return a rectangle of proper size
    return pg.Rect(x_margin + col * (cell_width + 2), y_margin + row * (cell_height + 2) + title_bar, cell_width, cell_height)

# Render text on pygame surface (game board)
def draw_text(surface, text, size, color, center):
    # Initialize font object with default size none
    font = pg.font.SysFont(None, size)

    # Render text into (source) surface object (img)
    img = font.render(text, True, color)

    # Make rectangle object
    rect = img.get_rect(center=center)

    # Draw text image on surface
    surface.blit(img, rect)

# Render title and display on screen
def draw_title(surface, message, moves):
    # Create rectangle object on (destination) surface, gray color, width of window, and specified height
    pg.draw.rect(surface, (240, 242, 245), (0, 0, window_width, title_bar))
   
    # Draw message (game name) on the title bar
    draw_text(surface, message, 24, (22,  27,  34), (20 + 230, title_bar//2))
    
    # Display how many moves user has right below title bar
    draw_text(surface, f"Moves: {moves}", 24, (22,  27,  34), (window_width - 90, title_bar//2))

# Render and make the game board
def draw_board(surface, visited, start, goal, closures, current, message, display_closures):
    # Fill the destination surface object with white-ish color
    surface.fill((246, 248, 250))

    # Initialize moves value as at least 0, but the length of the visited array (-1 to discount starting state)
    moves = max(0, len(visited) - 1)
    
    # Call draw_title to display number of moves and title bar
    draw_title(surface, message, moves)

    # Create array of neighbors to search as long as current state is valid
    if current is not None:
        neighbors = gl.find_neighbors(current)
    else:
        neighbors = []

    # Row major traversal to draw gameboard
    for row in range(gl.rows):
        for col in range(gl.cols):
            # Get the state at the current location and only continue to draw if it's a valid state
            state = gl.US_GRID[row][col]
            if not state:
                continue

            color = (255, 255, 255) # white

            # Make the cell at the given state cell coordinates
            cell = make_cell(row, col)

            # Set the color in the cell to different colors depending on their type
            if (row, col) == start:
                color = (208, 240, 208) # light green
            elif (row, col) == goal:
                color = (208, 216, 255) # light blue
            elif (row, col) in visited:
                color = (233, 247, 255) # blue/green

            # Create and draw rectangle object 
            pg.draw.rect(surface, color, cell, border_radius=6)
            pg.draw.rect(surface, (220, 225, 232), cell, 2, border_radius=6)

            # Redraw visited state with visited color
            if (row, col) in neighbors and (row, col) not in visited:
                pg.draw.rect(surface, (180, 205, 250), cell, 4, border_radius=6)

            # Draw X over closed states if this is what the user is visiting (hide until clicked)
            if display_closures and (row, col) in closures:
                pg.draw.line(surface, (180, 0, 0), cell.topleft, cell.bottomright, 3)
                pg.draw.line(surface, (180, 0, 0), cell.topright, cell.bottomleft, 3)

            # Draw the state label with it's two-letter abreviation (make sure text is centered)
            draw_text(surface, state, 24, (22, 27, 34), cell.center)
    
    # Update the entire screen to display the changes (double buffering method to prevent flicker)
    pg.display.flip()

# Draw the title and subtitle and update screen
def draw_game(surface, title, subtitle):
    # Create a semi-transparent (SRCALPHA) black surface (overlay) the size of the window
    overlay = pg.Surface((window_width, window_height), pg.SRCALPHA).fill((0,0,0,140))

    # Create rectangle object for popup window
    popup = pg.Rect(0,0, min(460, window_width - 40), 200)
    
    # Calculate size to fill window and fits within boundaries with padding, centered initially at (0,0)
    popup_center = (window_width // 2, window_height // 2)

    # Draw main white background of the popup rectangle onto the surface with rounded corners (border_radius=12)
    pg.draw.rect(surface, (255, 255, 255), popup, border_radius=12)
    
    # Draw popup border
    pg.draw.rect(surface, (220, 225, 232), popup, width=2, border_radius=12)

    # Call draw_text to render title ('Rail Route!') and subtitle ('click neighbors...')
    draw_text(surface, title, 32, (22,  27,  34), (popup.centerx, popup.top + 60))
    draw_text(surface, subtitle, 22, (70,70,70), (popup.centerx, popup.top + 105))

    # Update screen
    pg.display.flip()

    # Enters a blocking infinite loop to keep the popup displayed until the user interacts
    while True:
        # Iterate through pending events in the Pygame event queue
        for event in pg.event.get():
            # If the user clicks the window close button (X), the game quits the loop and exits the system
            if event.type == pg.QUIT: 
                pg.quit()
                sys.exit(0)
            # If the user presses a keyboard key or a mouse button, the loop is broken so screen can update
            if event.type in (pg.KEYDOWN, pg.MOUSEBUTTONDOWN): 
                False

def main():
    random.seed()

    # Get user input for starting state
    while True:
        start_state = input("Start state: ").strip().upper()
        
        # Check if the user input is a valid state abbreviation
        valid, message = gl.valid_state(start_state)
        if valid:
            # Convert abbreviation to a (row, col) cell on the grid
            start_cell = gl.find_state(start_state)
            if start_state is not None:
                break

        # If input is invalid, explain why and reprompt
        print(message)
    
    # Get user input for goal state
    while True:
        goal_state = input("End state: ").strip().upper()

        # Check if the user input is a valid state abbreviation
        valid, message = gl.valid_state(goal_state)

        # Make sure goal is different from the starting state
        if valid and goal_state != start_state:
            # Convert abbreviation to a (row, col) cell on the grid
            goal_cell = gl.find_state(goal_state)
            if goal_cell is not None:
                break
        
        # Update message to deter the start/goal from being equal
        if goal_state == start_state:
            print("Goal must be different from the start.")
        else:
            print(message)
    
    # Get user input for game_level difficulty
    game_level = input("Difficulty (Easy/Normal/Hard): ").strip().upper()
    
    # Normalize difficulty and set it to normal as default
    if game_level not in ("EASY", "NORMAL", "HARD"):
        game_level = "NORMAL"
    
    # Ask game_logic how many closures we should place based on difficulty
    num_closures = gl.difficulty(game_level, start_cell, goal_cell)

    # Randomly generate closures while keeping at least one valid path
    closures = gl.make_closures(num_closures, start_cell, goal_cell)
    
    # Initialize of all cells the player has visited so far (start is visited by default)
    visited = {start_cell}

    # Initialize player's current position on the board (starts at the start cell)
    current = start_cell

    # Initial status message shown in the title bar
    message = f"Click neighbors from {gl.US_GRID[start_cell[0]][start_cell[1]]} to {gl.US_GRID[goal_cell[0]][goal_cell[1]]}"
    
    # Make sure closures are hidden from the user
    display_closures = False

    # Start the game
    game_over = False

    # Initialize pygame
    pg.init()
    pg.display.set_caption("Rail Route!")
    
    # Create the main window surface with double buffing
    screen = pg.display.set_mode((window_width, window_height), pg.SCALED | pg.DOUBLEBUF, vsync=1)
    
    # Main game loop for controling movement
    while True:
        # Process all pending events (keyboard, mouse, window close, etc.)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                # Shutdown game if user is done
                pg.quit(); sys.exit(0)

            # Handle mouse clicks only if the game is still active
            if event.type == pg.MOUSEBUTTONDOWN and not game_over:
                mouse_x, mouse_y = event.pos
                clicked_state = None

                # Loop through cells to determine which (if any) grid cell was clicked
                for row in range(gl.rows):
                    for col in range(gl.cols):
                        # Skip empty cells
                        if not gl.US_GRID[row][col]:
                            continue

                        # If it's a valid state and user clicked it, update current value
                        if make_cell(row, col).collidepoint(mouse_x, mouse_y):
                            clicked_state = (row, col)
                            break
                    
                    if clicked_state:
                        break

                # If the click was not on a valid state cell, ignore it   
                if clicked_state is None:
                    pass

                # If player clicks on the cell they are already in, skip it and tell them
                elif clicked_state == current:
                    message = "You're already here, pick a neighbor."

                # Compute valid neighbors from the current cell and tell user if it's not okay
                elif clicked_state not in gl.find_neighbors(current):
                    message = "Not a valid move."

                # Reject moves that are not to a neighboring state
                elif clicked_state in visited:
                    message = "Already visited, pick a neighbor."

                # At this point, clicked_state is a valid, unvisited neighbor so update visited
                else:
                    visited.add(clicked_state)

                    # Loosing condition if user hits closed track
                    if clicked_state in closures:
                        game_over = True

                        # Reveal all closures on the board
                        display_closures = True

                        # Draw final board state with closures shown
                        draw_board(screen, visited, start_cell, goal_cell, closures, current, message, display_closures)
                        draw_game(screen, "Track Closed!", "Your train can't proceed.")
                        pg.quit(); sys.exit(0)
                    
                    # Normal move, update state and message
                    current = clicked_state
                    message = f"Now in {gl.US_GRID[current[0]][current[1]]}"

                    # Win condition, when the player reches a goal cell
                    if current == goal_cell:
                        game_over = True

                        # Draw final board state at the goal
                        draw_board(screen, visited, start_cell, goal_cell, closures, current, "Clear track!", display_closures)
                        
                        # Moves is number of steps taken after leaving the start
                        moves = max(0, len(visited) -1)

                        # Show victory popup with move count
                        draw_game(screen, "Clear Track!", f"Reached {gl.US_GRID[goal_cell[0]][goal_cell[1]]} in {moves} moves.")
                        pg.quit()
                        sys.exit(0)

        # After handling all events, redraw the full board for this frame
        draw_board(screen, visited, start_cell, goal_cell, closures, current, message, display_closures)

if __name__ == "__main__":
    main()