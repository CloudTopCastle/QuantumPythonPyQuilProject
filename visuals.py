import tkinter as tk
from tkinter import font as tkfont
import game_data as gd
import game_logic as gl
from typing import Literal
import random


markers_list = []
turn_markers = []
score_board = []
canvas = None


class FootballField(tk.Canvas):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.logical_length = 120.0
        self.logical_width = 53
        self.background_color = "#274026"
        self.turf_stripe_light = "#2f7b2f"
        self.turf_stripe_dark = "#256025"
        self.sideline_color = "white"
        self.hash_color = "white"
        self.yard_line_color = "white"
        self.endzone_colors = ("#0039a6", "#a60000")
        self.number_color = "white"
        self.bind("<Configure>", self.on_resize)
        self.draw_field(self.winfo_reqwidth() or 600, self.winfo_reqheight() or 800)

    def on_resize(self, event):
        self.delete("all")
        global markers_list
        markers_list = []  # Clear existing markers on resize
        global turn_markers
        turn_markers = []  # Clear existing markers on resize
        global score_board
        score_board = []  # Clear existing markers on resize
        self.draw_field(event.width, event.height)

    def draw_field(self, width, height):
        self.configure(bg="gray10")
        self.delete("all")

        pad = 2  # minimal margin around the field
        avail_w = max(100, width - 2 * pad)
        avail_h = max(200, height - 2 * pad)

        aspect = self.logical_length / self.logical_width
        fh = avail_h
        fw = fh / aspect
        if fw > avail_w:
            fw = avail_w
            fh = fw * aspect

        x0 = (width - fw) / 2
        y0 = (height - fh) / 2
        x1 = x0 + fw
        y1 = y0 + fh

        self.create_rectangle(x0, y0, x1, y1, fill=self.background_color, width=0)

        def yard_to_y(yard):
            frac = yard / self.logical_length
            return y0 + frac * fh

        stripe_count = 11
        for i in range(1, stripe_count):
            sy0 = yard_to_y(i * 10)
            sy1 = yard_to_y((i + 1) * 10)
            color = self.turf_stripe_light if i % 2 == 0 else self.turf_stripe_dark
            self.create_rectangle(x0, sy0, x1, sy1, fill=color, width=0)

        sideline_inset = fw * 0.03
        field_inner_x0 = x0 + sideline_inset
        field_inner_x1 = x1 - sideline_inset
        field_inner_y0 = y0 + sideline_inset
        field_inner_y1 = y1 - sideline_inset

        self.create_rectangle(field_inner_x0, field_inner_y0, field_inner_x1, field_inner_y1,
                              outline=self.sideline_color, width=max(2, fw * 0.007))

        ez_height = (10.0 / self.logical_length) * fh
        self.create_rectangle(field_inner_x0, field_inner_y0,
                              field_inner_x1, yard_to_y(10),
                              fill=self.endzone_colors[0], width=0)
        self.create_rectangle(field_inner_x0, field_inner_y1,
                              field_inner_x1, yard_to_y(110),
                              fill=self.endzone_colors[1], width=0)

        playing_y0 = field_inner_y0 + ez_height
        playing_y1 = field_inner_y1 - ez_height
        line_width = max(1, int(fw * 0.0025))

        for yard in range(10, 111, 5):
            yy = yard_to_y(yard)
            lw = line_width * (2 if yard % 10 == 0 else 1)
            self.create_line(field_inner_x0, yy, field_inner_x1, yy, fill=self.yard_line_color, width=lw)

            if yard % 10 == 0:
                if yard <= 50:
                    label = str(yard - 10)
                else:
                    label = str(120 - yard - 10)
                if label and label != "0":
                    font_size = max(8, int(fw * 0.05))
                    fnt = tkfont.Font(size=font_size, weight="bold")
                    offset_x = fw * 0.12
                    self.create_text(field_inner_x0 + offset_x, yy - font_size / 2,
                                     text=label, fill=self.number_color, font=fnt, anchor="w")
                    self.create_text(field_inner_x1 - offset_x, yy - font_size / 2,
                                     text=label, fill=self.number_color, font=fnt, anchor="e")

        hash_length = max(2, fw * 0.008)
        left_hash_x = field_inner_x0 + (field_inner_x1 - field_inner_x0) * (5/16)
        right_hash_x = field_inner_x0 + (field_inner_x1 - field_inner_x0) * (11/16)

        for yard in range(10, 111):
            yy = yard_to_y(yard)
            if playing_y0 <= yy <= playing_y1:
                self.create_line(left_hash_x - hash_length/2, yy, left_hash_x + hash_length/2, yy,
                                 fill=self.hash_color, width=1)
                self.create_line(right_hash_x - hash_length/2, yy, right_hash_x + hash_length/2, yy,
                                 fill=self.hash_color, width=1)

        ez_font_size = max(12, int(fw * 0.06))
        ez_font = tkfont.Font(size=ez_font_size, weight="bold")
        self.create_text((field_inner_x0 + field_inner_x1)/2,
                         field_inner_y0 + ez_height/2,
                         text="Player 1", fill="white", font=ez_font)
        self.create_text((field_inner_x0 + field_inner_x1)/2,
                         field_inner_y1 - ez_height/2,
                         text="Player 2", fill="white", font=ez_font)



        # Makeshift Scoreboard
        self.text_p1 = self.create_text( field_inner_x0 - fw * 0.21, ((field_inner_y0 + field_inner_y1) / 2) - 40,
            text=str("Player 1"),
            fill="white",
            font=tkfont.Font(size=int(fw * 0.06), weight="bold"))
        
        p1s = ScoreBoardMarker(field_inner_x0 - fw * 0.21, (field_inner_y0 + field_inner_y1) / 2, int(fw * 0.08), str(gd.player1.score), self)
        score_board.append(p1s)
        

        self.text_p2 = self.create_text( field_inner_x1 + fw * 0.21, ((field_inner_y0 + field_inner_y1) / 2) - 40,
            text=str("Player 2"),
            fill="white",
            font=tkfont.Font(size=int(fw * 0.06), weight="bold"))
        
        p2s = ScoreBoardMarker(field_inner_x1 + fw * 0.21, (field_inner_y0 + field_inner_y1) / 2, int(fw * 0.08), str(gd.player2.score), self)
        score_board.append(p2s)
        



        # turn markers
        p1m = TurnMarker(70, 295, 17, "Your turn!", self)
        p2m = TurnMarker(543, 295, 17, "Your turn!", self)
        p1m.draw(gd.player1_turn)
        p2m.draw((not gd.player1_turn))
        turn_markers.append(p1m)
        turn_markers.append(p2m)
        


        # ---- YELLOW CIRCLES + CONNECTING LINES ----
        # Center of the field
        mid_x = (field_inner_x0 + field_inner_x1) / 2
        mid_y = yard_to_y(60)

        circle_radius = min(fw, fh) * 0.1
        spacing = circle_radius * 6

        # Define the 6 positions
        positions = [
            (mid_x - spacing / 2, mid_y - spacing / 2),  # top-left
            (mid_x + spacing / 2, mid_y - spacing / 2),  # top-right
            (mid_x - spacing / 2, mid_y + spacing / 2),  # bottom-left
            (mid_x + spacing / 2, mid_y + spacing / 2),  # bottom-right
            (mid_x,                 mid_y - spacing * 1.3),  # above
            (mid_x,                 mid_y + spacing * 1.3),  # below
        ]

            

        # White lines list
        lines = [[2, 1, "<= X,Z,H =>          <= X,Z,H =>"],
                 [3, 0, "<= X,Y =>          <= X,Y =>"],
                 [3, 5, "<== H ==>"],
                 [2, 5, "S ==>"],
                 [1, 4, "<== S"],
                 [4, 0, "<== H ==>"],
                 [3, 2, "<== sqrt(X)"],
                 [1, 3, "sqrt(X) ==>"],
                 [2, 0, "sqrt(X) ==>"],
                 [0, 1, "sqrt(X) ==>"]]
        
        for line in lines:
            start_idx, end_idx, label = line
            x1, y1 = positions[start_idx]
            x2, y2 = positions[end_idx]
            self.create_line(x1, y1, x2, y2, fill="white", width=20)
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            angle = 0

            if line == lines[0]:
                # mid_x += circle_radius
                # mid_y -= circle_radius
                angle = 45
            elif line == lines[1]:
                # mid_x -= circle_radius
                # mid_y -= circle_radius
                angle = -45

            elif line == lines[2]:
                angle = 57
            elif line == lines[3]:
                angle = -57
            elif line == lines[4]:
                angle = -57
            elif line == lines[5]:
                angle = 57
            

            elif line == lines[7]:
                angle = -90
            elif line == lines[8]:
                angle = 90


            self.create_text(mid_x, mid_y, text=label, fill="Black", angle=angle,
                             font=tkfont.Font(size=int(circle_radius * 0.35), weight="bold"))

        # Labels corresponding to Qubit Touchdown states
        labels = ["|1>", "|i>", "|-i>", "|0>", "|->", "|+>"]

        # Create circle markers and put them in the list
        for (pos, label) in zip(positions, labels):
            cx, cy = pos
            marker = CircleMarker(cx, cy, circle_radius, label, canvas=self, color="red" if gd.ball_state == label else "#f2e200")
            markers_list.append(marker)
            marker.draw(marker.canvas)


class RoundedButton(tk.Canvas):
    """A rounded corner button that toggles color when clicked."""
    def __init__(self, master, text, radius=25,
                 bg="#666666", fg="#f5f5f5", active_bg="#a60000",
                 font=("Helvetica", 18, "bold"), **kwargs):
        super().__init__(master, highlightthickness=0, bg=master["bg"], **kwargs)
        self.text = text
        self.radius = radius
        self.bg_color = bg
        self.active_bg = active_bg
        self.fg_color = fg
        self.font = font
        self.toggled = False
        self.bind("<Button-1>", self._clicked)
        self.draw_button()

    def draw_button(self, enabled=True):
        w, h = 110, 90
        r = self.radius
        self.configure(width=w, height=h)
        color = self.active_bg if self.toggled else self.bg_color
        self.delete("all")
        self.create_round_rect(2, 2, w-2, h-2, r, fill=color, outline="")
        self.create_text(w/2, h/2, text=self.text, fill=self.fg_color if enabled else color, font=self.font)

    def create_round_rect(self, x1, y1, x2, y2, r=25, **kwargs):
        points = [
            x1+r, y1,
            x2-r, y1,
            x2, y1,
            x2, y1+r,
            x2, y2-r,
            x2, y2,
            x2-r, y2,
            x1+r, y2,
            x1, y2,
            x1, y2-r,
            x1, y1+r,
            x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _clicked(self, event=None):
        self.toggled = not self.toggled
        self._reset_other_buttons()
        self.draw_button()

    def _disabled(self, arg):
        pass
    
    def _reset_other_buttons(self):
        for widget in self.master.winfo_children():
            if isinstance(widget, RoundedButton) and widget != self and widget.toggled:
                widget.toggled = False
                widget.draw_button()
                break


class PlayButton(RoundedButton):
    """A specialized rounded button for 'Play' functionality."""
    def __init__(self, master, id: Literal[1, 2], **kwargs):
        super().__init__(master, text=f"Play{id}", radius=30,
                         bg="#228B22", fg="white", active_bg="#32CD32",
                         font=("Helvetica", 20, "bold"), **kwargs)
        self.id = id

    def _clicked(self, event=None):
        # if every card in both hands are emtpy, print game over and return
        if all(card == "Empty" for card in gd.player1.hand) and all(card == "Empty" for card in gd.player2.hand):
            print("Game Over")
            # draw rectange in center of field with text "Game Over"
            rect_width = 500
            rect_height = 180
            field = self.master.master.children['!footballfield']
            mid_x = field.winfo_width() / 2
            mid_y = field.winfo_height() / 2
            field.create_rectangle(mid_x - rect_width/2, mid_y - rect_height/2,
                                   mid_x + rect_width/2, mid_y + rect_height/2,
                                   fill="black", outline="white", width=4)
            field.create_text(mid_x, mid_y - 20, text="Game Over", fill="white",
                              font=tkfont.Font(size=32, weight="bold"))
            
            # write the scores below the game over text
            field.create_text(mid_x, mid_y + 40,
                              text=f"Final Scores - Player 1: {gd.player1.score}  Player 2: {gd.player2.score}",
                              fill="white", font=tkfont.Font(size=20, weight="bold"))
            return "Game Over"

        # get the selected card from the toggled button
        selected_card = None
        for widget in self.master.winfo_children():
            if isinstance(widget, RoundedButton) and widget.toggled:
                selected_card = widget
                break

        # get gate
        gate = selected_card.text if selected_card else None

        # Reset any toggled buttons in the parent frame
        super()._reset_other_buttons()

        # Player 1's turn logic
        if gd.player1_turn and self.id == 1:
            enable_buttons(1)
            if selected_card and selected_card.text != "Empty":
                # update player 1's hand
                gd.player1.hand.remove(selected_card.text)
                gd.player1.draw_card()
                selected_card.text = gd.player1.hand[-1] if gd.player1.hand else "Empty"
                selected_card.draw_button()

                # disable player 1's buttons and enable player 2's
                disable_buttons(1)

                # run game logic to play the card
                gl.run_game(gate)

                #update visuals
                set_qubit_state(gd.ball_state)

                # Switch turn to player 2
                gd.player1_turn = False  
                draw_turn_markers()


        # Player 2's turn logic
        elif gd.player1_turn == False and self.id == 2:
            enable_buttons(2)
            if selected_card and selected_card.text != "Empty":
                # update player 2's hand with a new card
                gd.player2.hand.remove(selected_card.text)
                gd.player2.draw_card()
                selected_card.text = gd.player2.hand[-1] if gd.player2.hand else "Empty"
                selected_card.draw_button()

                # disable player 2's buttons and enable player1's
                disable_buttons(2)

                # run game logic and play the card
                gl.run_game(gate)

                # update visuals
                set_qubit_state(gd.ball_state)

                # Switch turn to player 1
                gd.player1_turn = True 
                draw_turn_markers()
        
        update_scores()


class CircleMarker:
    def __init__(self, x, y, radius, state, canvas, color="#f2e200"):
        self.x = x
        self.y = y
        self.radius = radius
        self.label = state[1:-1]
        self.color = color
        self.canvas = canvas
        self.state = state

    def draw(self, canvas):
        canvas.create_oval(self.x - self.radius, self.y - self.radius,
                            self.x + self.radius, self.y + self.radius,
                            fill=self.color, outline="white", width=2)
        canvas.create_text(self.x, self.y, text=self.label, fill="black",
                            font=tkfont.Font(size=int(self.radius * 1), weight="bold", slant="italic"))


class TurnMarker:
    def __init__(self, x, y, size, text, canvas):
        self.x = x
        self.y = y
        self.size = size
        self.canvas = canvas
        self.text = text

    def draw(self, enabled=True):
        self.canvas.create_rectangle((self.x - (self.size * 3.5)), (self.y - self.size), 
                                     (self.x + (self.size * 3.5)), (self.y + self.size), 
                                     fill="gray10", width=0)
        self.canvas.create_text(self.x, self.y, text=self.text, fill="red" if enabled else "gray10",
                            font=tkfont.Font(size=self.size))


class ScoreBoardMarker:
    def __init__(self, x, y, size, text, canvas):
        self.x = x
        self.y = y
        self.size = size
        self.canvas = canvas
        self.text = text

    def draw(self, text="0"):
        self.canvas.create_rectangle((self.x - self.size), (self.y - self.size), 
                                     (self.x + self.size), (self.y + self.size), 
                                     fill="gray10", width=0)
        self.canvas.create_text(self.x, self.y, text=text, fill="white",
                            font=tkfont.Font(size=self.size))


def set_qubit_state(state: Literal["|0>", "|1>", "|+>", "|->", "|i>", "|-i>"]):
    # find the corresponding marker and highlight it
    for marker in markers_list:
        if marker.state == state:
            # highlight this marker (e.g., change its color)
            marker.color = "red"  # example highlight color
            marker.draw(marker.canvas)  # redraw the marker to reflect the color change
            pass
        else:
            # reset other markers to default color
            marker.color = "#f2e200"  # default color
            marker.draw(marker.canvas)  # redraw the marker to reflect the color change
            pass
   

def disable_buttons(player: Literal[1, 2]):
    if player == 1:
        # disable player 1's buttons 
        for button in gd.player1_buttons:
            button.bind("<Button-1>", button._disabled)
            button.draw_button(enabled=False)

    if player == 2:
        # disable player 2's buttons
        for button in gd.player2_buttons:
            button.bind("<Button-1>", button._disabled)
            button.draw_button(enabled=False)


def enable_buttons(player: Literal[1, 2]):
    if player == 1:
        # enable player 1's buttons
        for button in gd.player1_buttons:
            button.bind("<Button-1>", button._clicked)
            button.draw_button(enabled=True)

    if player == 2:
        # enable player 2's buttons
        for button in gd.player2_buttons:
            button.bind("<Button-1>", button._clicked)
            button.draw_button(enabled=True)


def draw_turn_markers():
    turn_markers[0].draw(gd.player1_turn)
    turn_markers[1].draw((not gd.player1_turn))


def update_scores():
    score_board[0].draw(gd.player1.score)
    score_board[1].draw(gd.player2.score)


def main():
    # Put ball into play
    ball_position, gd.ball_history = gl.put_ball_into_play(gd.turn_program)
    gd.ball_in_play = True

    # Track qubit state
    gd.ball_state = ball_position

    # Draw hands for players
    gd.cards = gl.shuffle_array(gd.cards)
    for i in range(5):
        gd.player1.draw_card()
        gd.player2.draw_card()

    # Determine current player turn
    gd.player1_turn = random.randint(0,1) == 0
    print(f'Player 1\'s turn: {gd.player1_turn}')
    
    root = tk.Tk()
    root.resizable(False, False)
    root.title("Qubit Touchdown")
    root.configure(bg="#444444")
    root.geometry("850x800")

    left_frame = tk.Frame(root, bg="#444444")
    left_frame.pack(side="left", fill="y", padx=3, pady=10)

    right_frame = tk.Frame(root, bg="#444444")
    right_frame.pack(side="right", fill="y", padx=3, pady=10)
    
    for lbl in gd.player1.hand:
        btn_left = RoundedButton(left_frame, text=lbl)
        gd.player1_buttons.append(btn_left)
        btn_left.pack(pady=14)

    for lbl in gd.player2.hand:
        btn_right = RoundedButton(right_frame, text=lbl)
        gd.player2_buttons.append(btn_right)
        btn_right.pack(pady=14)
    
    btn_left = PlayButton(left_frame, 1)
    btn_left.pack(pady=50)

    btn_right = PlayButton(right_frame, 2)
    btn_right.pack(pady=50)

    field = FootballField(root, bg="gray10", highlightthickness=0)
    field.pack(fill="both", expand=True, padx=2, pady=5)

    gd.field = field
    
    disable_buttons(1)
    disable_buttons(2)

    root.mainloop()


if __name__ == "__main__":
    main()
