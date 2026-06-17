"""
Course Number: ENGR 13300
Semester: Fall 2025

Description:
    Game logic program for the Rail Route game. User selects a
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

# Use for random closures
import random

# Initialize board grid, 2D matrix of strings representing a state
US_GRID = [
    ["WA","ID","MT","ND","MN","WI","MI","VT","NH","ME"],
    ["OR","NV","WY","SD","IA","IL","IN","NY","MA","RI"],
    ["CA","UT","CO","NE","KS","MO","KY","OH","PA","CT"],
    ["AZ","NM","OK","AR","TN","WV","VA","MD","NJ","DE"],
    ["",  "TX","LA","MS","AL","GA","SC","NC","",  "" ],
    ["",  "",  "",  "",  "",  "FL","",  "",  "",  "" ],
]

# Initalize rows and cols to the length and width of the grid 
rows, cols = len(US_GRID), len(US_GRID[0])

# Loop through to find index of the passed in state label
def find_state(state):
    # Row major traversal
    for row in range(rows):
        for col in range(cols):
            # Compare the grid state at the cell to the passed in state to see if they match and return the cell if they do
            if US_GRID[row][col] == state.strip().upper():
                return row, col
    return None

# Use offsets array to traverse through potential states and get/return their coordinates
def find_neighbors(cell):
    # Unpack the input cell tuple into row and column indices
    row_index, col_index = cell

    # Create array of possible directional offsets for a 4-way (up, down, left, right) neighbor check
    offsets = [(-1, 0), (1, 0), (0,-1), (0, 1)]

    # Initialize empty list to store coordinates of valid next moves
    valid_neighbors = []

    # Loop through each potential offset to calculate neighbor coordinates
    for candidate_row, candidate_col in offsets:
        # Calculate the potential neighbor's coordinates
        next_row = row_index + candidate_row
        next_col = col_index + candidate_col
        in_bounds = (0 <= next_row < rows) and (0 <= next_col < cols)
        
        # Check if the calculated coordinates are within the defined grid boundaries
        if not in_bounds:
            continue
        
        # Check if the cell is a state and isn't empty (if it's empty just continue)
        valid_state = US_GRID[next_row][next_col] != ""
        if not valid_state:
            continue
        
        # If it's in bounds and a real state, add it to the valid list
        valid_neighbors.append((next_row, next_col))
    return valid_neighbors

# Check that the state is real
def valid_state(state):
    # Normalize the message for simpler comparison
    state = state.strip().upper()
    
    # Make sure it's a two-letter state code and that it's real (can be found in the grid)
    if len(state) != 2:
        return False, "Enter a valid 2-letter US state code."
    if find_state(state) is None:
        return False, "Enter a valid 2-letter US state code."
    return True, ""

# Find one shortest path from start state cell to goal state cell avoiding closed tracks
# Breadth first search to ensure game is winnable
def find_path(start_cell, goal_cell, closures):
    # Initialize array for queue and dictionary for previously checked cells
    queue = [start_cell]
    previous = {start_cell: None}
    
    while queue:
        # Take, "pop" the first element in the queue
        current = queue.pop(0)

        # End search if we've reached the goal cell
        if current == goal_cell:
            path = []
            node = current

            # Add the ndoe we were just in to path
            while node is not None:
                path.append(node)
                node = previous[node]

            # Return the completed path list from start to goal cell
            return list(reversed(path))
        
        # Visit each of the neighbors given by the list of possible neighbors
        for neighbor in find_neighbors(current):
            # Ensure neighbor isn't a state we've visited and isn't closed
            if neighbor in previous or neighbor in closures:
                continue

            # Add what we just visited to the list and queue for next searches
            previous[neighbor] = current
            queue.append(neighbor)
    
    # Return none if there's no possible path to remake board
    return None

# Check to ensure we are closing tracks that aren't necessary for gameplay and use random sample to close a few tracks depending on difficulty
def make_closures(num_closures, start_cell, goal_cell):
    # Make sure that there's a real path so the game is winnable before closing tracks
    valid_path = find_path(start_cell, goal_cell, closures=[])
    if valid_path is None:
        return []
    
    # Create a list of all the state tiles that aren't empty
    all_cells = []
    
    # Row major traversal to list all the cells that have states (don't close empty grid spots around the states)
    for row in range(rows):
        for col in range(cols):
            if US_GRID[row][col] != "":
                all_cells.append((row, col))

    # Make a list of states to avoid clousres (ensure there's a safe path) and make sure start/end are in it
    avoid = list(valid_path)
    if start_cell not in avoid:
        avoid.append(start_cell)
    if goal_cell not in avoid:
        avoid.append(goal_cell)
    
    # Make a list of state cells that are able to be blocked
    valid_closures = []
    for cell in all_cells:
        if cell not in avoid:
            valid_closures.append(cell)
    
    # Assure num closures to be = or < length of possible closures
    if num_closures > len(valid_closures):
        num_closures = len(valid_closures)
    
    # Randomly choose "num_closures" amount of unique cells from the valid list to set as closed
    closures = random.sample(valid_closures, num_closures)

    # Return the list of closed state tracks
    return closures

# Depending on selected difficulty level, create a certain amount of closed tracks
def difficulty(difficulty_selection, start_cell, goal_cell):
    # Normalize text for comparison
    difficulty_selection = difficulty_selection.strip().upper()

    # Set numbers to the difficulty scale
    level_scale = {"EASY": 0.12, "NORMAL": 0.20, "HARD": 0.28}
    percent = level_scale.get(difficulty_selection, 0.2)

    # Loop through all the cells to create a list of all state names
    all_cells = []
    for row in range(rows):
        for col in range(cols):
            if US_GRID[row][col] != "":
                all_cells.append((row, col))

    # Only keep the valid cells
    valid_cells = []
    for cell in all_cells:
        if cell != start_cell and cell != goal_cell:
            valid_cells.append(cell)

    num_closures = int(len(valid_cells) * percent)
    return max(1, num_closures)