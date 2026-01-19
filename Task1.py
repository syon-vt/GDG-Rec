import tkinter as tk
from turtle import RawTurtle, TurtleScreen

# --- 1. THE RECURSIVE ENGINE ---
def expand_string(axiom, rules_dict, iterations):
    current_string = axiom
    for _ in range(iterations):
        # Parallel replacement: build the next string symbol by symbol
        next_string = "".join([rules_dict.get(char, char) for char in current_string])
        current_string = next_string
    return current_string

# --- 2. THE COMMAND PARSER & RENDERER ---
def run_generation():
    # Retrieve user input from entry boxes
    axiom = axiom_entry.get()
    angle = float(angle_entry.get())
    iters = int(iter_slider.get())
    
    # Parse rules (Format: F:F+F)
    rules_raw = rules_entry.get().split(',')
    rules_dict = {}
    for r in rules_raw:
        if ":" in r:
            k, v = r.split(":")
            rules_dict[k.strip()] = v.strip()

    # Expand the grammar
    instructions = expand_string(axiom, rules_dict, iters)
    
    # Setup Turtle State
    screen.tracer(0, 0) # Real-time optimization
    t.clear()
    t.reset()
    t.penup()
    t.goto(0, -200) # Start lower on screen
    t.setheading(90)
    t.pendown()
    
    stack = [] # For branching [ ]
    step_length = 5 # Fixed step for clarity
    
    # Draw logic
    for char in instructions:
        if char == 'F':
            t.forward(step_length)
        elif char == '+':
            t.right(angle)
        elif char == '-':
            t.left(angle)
        elif char == '[':
            # Save position and heading (Push)
            stack.append((t.position(), t.heading()))
        elif char == ']':
            # Restore position and heading (Pop)
            pos, head = stack.pop()
            t.penup()
            t.setposition(pos)
            t.setheading(head)
            t.pendown()
            
    screen.update()

# --- 3. GUI LAYOUT (TKINTER) ---
root = tk.Tk()
root.title("L-System Procedural Renderer")

# Input Dashboard
dash = tk.Frame(root, padx=10, pady=10)
dash.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(dash, text="Axiom").pack()
axiom_entry = tk.Entry(dash)
axiom_entry.insert(0, "F")
axiom_entry.pack()

tk.Label(dash, text="Rules (Key:Value)").pack()
rules_entry = tk.Entry(dash)
rules_entry.insert(0, "F:FF+[+F-F-F]-[-F+F+F]")
rules_entry.pack()

tk.Label(dash, text="Angle").pack()
angle_entry = tk.Entry(dash)
angle_entry.insert(0, "22.5")
angle_entry.pack()

tk.Label(dash, text="Iterations").pack()
iter_slider = tk.Scale(dash, from_=1, to=5, orient=tk.HORIZONTAL)
iter_slider.set(4)
iter_slider.pack()

btn = tk.Button(dash, text="Generate", command=run_generation, bg="blue", fg="white")
btn.pack(pady=10)

# Turtle Canvas
canvas = tk.Canvas(root, width=600, height=600, bg="white")
canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

# Link Turtle to Canvas
screen = TurtleScreen(canvas)
t = RawTurtle(screen)
t.hideturtle()

root.mainloop()