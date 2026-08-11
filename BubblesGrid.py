from math import atan2, dist

import consts
import Bubble
import random
import Screen

bubbles_grid = []


def create():
    global bubbles_grid
    bubbles_grid = [
        create_bubble_row(row, row_start=0, row_length=consts.BUBBLE_GRID_COLS)
        for row in
        range(consts.BUBBLE_GRID_START_ROWS)]

    # Create an empty row for future bubbles
    last_row = consts.BUBBLE_GRID_START_ROWS
    bubbles_grid.append(create_empty_row(last_row))


def create_empty_row(row_number):
    return [Bubble.create(Bubble.calc_center_x(col, row_number, 0),
                          Bubble.calc_center_y(row_number),
                          consts.NO_BUBBLE)
            for col in range(consts.BUBBLE_GRID_COLS)]


def put_bubble_in_grid(bubble, location):
    bubbles_grid[location[0]][location[1]]["color"] = bubble["color"]


def should_bubbles_pop(same_color_cluster):
    return len(same_color_cluster) >= consts.MIN_CLUSTER_SIZE_TO_POP


# Returns a list of the locations in the bubbles grid that are a part of the
# cluster
def get_same_color_cluster(start_location, color, locations_checked):
    start_row, start_col = start_location
    locations_checked.append(start_location)
    neighbors_directions = get_neighbors_directions(start_row)

    if bubbles_grid[start_row][start_col]["color"] != color:
        return []

    same_color_cluster = [start_location]

    for direction in neighbors_directions:
        new_row = start_row + direction[0]
        new_col = start_col + direction[1]
        new_location = (new_row, new_col)

        if 0 <= new_row < len(bubbles_grid) and \
                0 <= new_col < consts.BUBBLE_GRID_COLS and \
                new_location not in locations_checked:
            same_color_cluster += get_same_color_cluster(new_location,
                                                         color,
                                                         locations_checked)

    return same_color_cluster


def get_neighbors_directions(row_number):
    neighbors_directions = [(0, -1), (0, + 1)]

    if row_number % 2 == 0:
        neighbors_directions += [(-1, -1), (-1, 0), (1, -1), (1, 0)]
    else:
        neighbors_directions += [(-1, 0), (-1, 1), (1, 0), (1, 1)]

    return neighbors_directions


def pop_bubbles(bubbles_to_pop_locations):
    bubbles_popped = []
    for bubble_location in bubbles_to_pop_locations:
        bubbles_popped.append(Bubble.pop(bubbles_grid, bubble_location))

    return bubbles_popped


def animate_bubbles_pop(bubbles_popping):
    bubbles_popping[0]["radius"] -= consts.BUBBLE_SMALLER_BY
    if bubbles_popping[0]["radius"] <= 0:
        bubbles_popping.remove(bubbles_popping[0])


# Deletes last empty lines after the last line. One last line should always be
# empty, but no more than that
def delete_last_empty_lines(num_of_lines_to_delete):
    last_line_index = len(bubbles_grid) - 1

    for row in range(last_line_index, last_line_index - num_of_lines_to_delete,
                     -1):
        bubbles_grid.pop(row)


def is_line_empty(line):
    for bubble in line:
        if bubble["color"] != consts.NO_BUBBLE:
            return False

    return True


def count_empty_lines():
    num_of_empty_lines = 0

    for row in range(len(bubbles_grid) - 1, -1, -1):
        if is_line_empty(bubbles_grid[row]):
            num_of_empty_lines += 1
        else:
            break

    return num_of_empty_lines


def set_one_empty_line():
    num_of_empty_lines = count_empty_lines()

    # There should always be exactly one empty line
    if num_of_empty_lines == 0:
        bubbles_grid.append(create_empty_row(row_number=len(bubbles_grid)))
    else:
        delete_last_empty_lines(num_of_empty_lines - 1)


def create_bubble_row(row_index, row_start, row_length):
    return [Bubble.create(Bubble.calc_center_x(col, row_index, row_start),
                          Bubble.calc_center_y(row_index),
                          random.choice(consts.bubble_colors)) for col in
            range(row_length)]


def add_first_line():
    bubbles_grid.insert(0, create_bubble_row(row_index=0, row_start=0,
                                             row_length=consts.BUBBLE_GRID_COLS))


def recalc_bubbles_locations():
    # There is no need to do so for the first line, since it was just added
    for row in range(1, len(bubbles_grid)):
        for col in range(consts.BUBBLE_GRID_COLS):
            bubbles_grid[row][col]["center_x"] = Bubble.calc_center_x(col, row,
                                                                      row_start=0)
            bubbles_grid[row][col]["center_y"] = Bubble.calc_center_y(row)


def add_new_line():
    add_first_line()
    recalc_bubbles_locations()


def get_length():
    return len(bubbles_grid)


def draw():
    for row in bubbles_grid:
        for bubble in row:
            if bubble["color"] != consts.NO_BUBBLE:
                Screen.draw_bubble(bubble)


def find_isolated_bubbles():
    isolated_bubbles = []

    # There is no need to go through the first line, because it can't be
    # isolated
    for row in range(1, len(bubbles_grid)):
        for col in range(len(bubbles_grid[row])):
            bubble_location = (row, col)
            if bubbles_grid[row][col]["color"] != consts.NO_BUBBLE and \
                    Bubble.is_isolated(bubbles_grid, bubble_location):
                isolated_bubbles.append(bubble_location)

    return isolated_bubbles


# -----------------------------------------------------------------------------
# ---------------------------------your code-----------------------------------
# -----------------------------------------------------------------------------

def find_bubble_location_in_grid(bullet_bubble):
    bubbleX = bullet_bubble["center_x"]
    bubbleY = bullet_bubble["center_y"]

    # track the closest empty cell
    closest_location = None
    closest_distance = None

    for row in range (0,len(bubbles_grid)):
        for col in range(0,len(bubbles_grid[row])):
            if bubbles_grid[row][col]["color"] == consts.NO_BUBBLE:
                gridX = bubbles_grid[row][col]["center_x"]
                gridY = bubbles_grid[row][col]["center_y"]

                distance = dist((bubbleX, bubbleY), (gridX, gridY))

                if closest_distance is None or distance < closest_distance:
                    closest_distance = distance
                    closest_location = (row, col)

    return closest_location

def is_grid_empty():
    # Returns True if there are no real (non-transparent) bubbles left
    # anywhere in the grid. Used to check if the user won.
    for row in bubbles_grid:
        if not is_line_empty(row):
            return False

    return True


def count_rows_with_bubbles():
    # Counts how many rows have at least one real (non-transparent) bubble.
    # We skip the last row, since it's always empty by design.
    count = 0

    for row in range(len(bubbles_grid) - 1):
        if not is_line_empty(bubbles_grid[row]):
            count += 1

    return count


def get_colors_in_grid():
    # returns a list of every color that currently appears on a real
    # (not invisible) bubble somewhere in the grid with no duplicates
    colors_in_grid = []

    for row in bubbles_grid:
        for bubble in row:
            if bubble["color"] != consts.NO_BUBBLE and \
                    bubble["color"] not in colors_in_grid:
                colors_in_grid.append(bubble["color"])

    return colors_in_grid