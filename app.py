from tkinter import *
from chatbot import chatbot_response
from PIL import Image, ImageDraw, ImageFont, ImageTk
import textwrap

# Load assets
try:
    bot_icon_img = Image.open("assets/chatbot_icon.png").convert("RGBA")
except Exception:
    bot_icon_img = None

# Generate a simple user avatar (colored circle) if none provided
def generate_avatar(color, size=64):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((0, 0, size-1, size-1), fill=color)
    return img

user_avatar_img = generate_avatar((76, 175, 80))
if bot_icon_img is None:
    bot_icon_img = generate_avatar((50, 50, 200))

# Keep references to PhotoImage to avoid GC
_IMG_CACHE = []

def load_text_font(size=18):
    # Use a higher-resolution system font when available
    for font_name in ["arial.ttf", "SegoeUI.ttf", "Calibri.ttf"]:
        try:
            return ImageFont.truetype(font_name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def render_bubble(text, bubble_color="#4CAF50", text_color=(255,255,255), max_width=480):
    # Render text into a rounded rectangle using Pillow
    font = load_text_font(18)
    lines = []
    # wrap text to fit
    wrapper = textwrap.TextWrapper(width=45)
    for paragraph in text.split('\n'):
        lines.extend(wrapper.wrap(paragraph) or [''])

    # measure text using a temporary draw
    tmp_img = Image.new('RGBA', (10, 10), (0,0,0,0))
    tmp_draw = ImageDraw.Draw(tmp_img)

    def measure(s):
        try:
            bbox = tmp_draw.textbbox((0,0), s, font=font)
            return bbox[2] - bbox[0], bbox[3] - bbox[1]
        except Exception:
            try:
                return tmp_draw.textsize(s, font=font)
            except Exception:
                mask = font.getmask(s)
                return mask.size

    max_line_width = max((measure(line)[0] for line in lines), default=0)
    line_height = measure('A')[1]
    line_spacing = 8
    padding_x = 14
    padding_y = 12
    img_w = min(max_width, max_line_width + padding_x*2)
    img_h = line_height * len(lines) + line_spacing * (len(lines) - 1) + padding_y*2

    img = Image.new('RGBA', (img_w + 8, img_h + 8), (0,0,0,0))
    draw = ImageDraw.Draw(img)

    # shadow below the bubble
    radius = 16
    shadow_color = (0, 0, 0, 80)
    shadow_rect = [4, 4, img_w + 4, img_h + 4]
    draw.rounded_rectangle(shadow_rect, radius=radius, fill=shadow_color)

    # rounded rectangle
    rect = [0, 0, img_w, img_h]
    draw.rounded_rectangle(rect, radius=radius, fill=bubble_color)

    # draw text
    y = padding_y
    for line in lines:
        draw.text((padding_x, y), line, font=font, fill=text_color)
        y += line_height + line_spacing

    return img

def add_message(parent_frame, sender, text):
    # Create container for a single message
    msg_container = Frame(parent_frame, bg=parent_frame['bg'])

    # Choose avatar and bubble color
    if sender == 'Bot':
        avatar_img = bot_icon_img.resize((60,60), Image.LANCZOS)
        bubble_color = (30, 41, 59)
    else:
        avatar_img = user_avatar_img.resize((60,60), Image.LANCZOS)
        bubble_color = (14, 165, 233)

    # Render bubble image
    bubble_img = render_bubble(text, bubble_color=bubble_color)

    # Compose avatar + bubble into a single horizontal frame
    if sender == 'Bot':
        # avatar on left
        avatar_tk = ImageTk.PhotoImage(avatar_img, master=root)
        bubble_tk = ImageTk.PhotoImage(bubble_img, master=root)
        _IMG_CACHE.extend([avatar_tk, bubble_tk])

        avatar_lbl = Label(msg_container, image=avatar_tk, bg=parent_frame['bg'])
        avatar_lbl.pack(side=LEFT, padx=(0,8))
        bubble_lbl = Label(msg_container, image=bubble_tk, bg=parent_frame['bg'])
        bubble_lbl.pack(side=LEFT, anchor='w')
        msg_container.pack(fill='x', pady=6, padx=10, anchor='w')
        try:
            chat_canvas.update_idletasks()
            chat_canvas.yview_moveto(1.0)
        except Exception:
            pass
    else:
        # user message right-aligned
        bubble_tk = ImageTk.PhotoImage(bubble_img, master=root)
        avatar_tk = ImageTk.PhotoImage(avatar_img, master=root)
        _IMG_CACHE.extend([bubble_tk, avatar_tk])

        bubble_lbl = Label(msg_container, image=bubble_tk, bg=parent_frame['bg'])
        bubble_lbl.pack(side=RIGHT, anchor='e')
        avatar_lbl = Label(msg_container, image=avatar_tk, bg=parent_frame['bg'])
        avatar_lbl.pack(side=RIGHT, padx=(8,0))
        msg_container.pack(fill='x', pady=6, padx=10, anchor='e')
        try:
            chat_canvas.update_idletasks()
            chat_canvas.yview_moveto(1.0)
        except Exception:
            pass

def send_message(event=None):
    user_message = entry_box.get()
    if not user_message.strip():
        return

    # Add user message bubble
    try:
        add_message(chat_frame, 'You', user_message)
    except Exception as e:
        print('Error adding user message:', e)
        return

    # Clear input field
    entry_box.delete(0, END)

    # Get bot response and add with avatar
    # Show typing indicator
    typing_id = add_typing_indicator()

    # Simulate typing delay based on message length
    delay = min(1500 + len(user_message)*20, 3000)

    def finish_response():
        try:
            remove_typing_indicator(typing_id)
            response = chatbot_response(user_message)
            add_message(chat_frame, 'Bot', response)
            # Auto-scroll
            try:
                chat_canvas.update_idletasks()
                chat_canvas.yview_moveto(1.0)
            except Exception:
                pass
        except Exception as e:
            print('Error generating/displaying bot response:', e)
            try:
                remove_typing_indicator(typing_id)
            except Exception:
                pass
            add_message(chat_frame, 'Bot', "Sorry, something went wrong.")

    root.after(delay, finish_response)

# Main Window Setup
root = Tk()
root.title("AI Student Chatbot")
root.geometry("980x720")
root.configure(bg="#07101d")

# Header with icon and title
header = Frame(root, bg="#0f172a")
header.pack(fill='x', padx=14, pady=(12,0))
if bot_icon_img is not None:
    h_img_tk = ImageTk.PhotoImage(bot_icon_img.resize((56,56), Image.LANCZOS), master=root)
    _IMG_CACHE.append(h_img_tk)
    h_img = Label(header, image=h_img_tk, bg="#0f172a")
    h_img.image = h_img_tk
    h_img.pack(side=LEFT, padx=12, pady=12)
title = Label(header, text="AI Student Chatbot", fg="white", bg="#0f172a", font=("Segoe UI", 24, 'bold'))
title.pack(side=LEFT, pady=12)
subtitle = Label(header, text="Smart student support with polished visuals", fg="#cbd5e1", bg="#0f172a", font=("Segoe UI", 11))
subtitle.pack(side=LEFT, padx=(12,0), pady=20)

# Chat container
chat_container = Frame(root, bg="#0b1220")
chat_container.pack(fill=BOTH, expand=True, padx=14, pady=(8,0))

chat_canvas = Canvas(chat_container, bg="#07101d", highlightthickness=0)
chat_canvas.pack(fill=BOTH, expand=True, side=LEFT)

scrollbar = Scrollbar(chat_container, orient=VERTICAL, command=chat_canvas.yview)
scrollbar.pack(side=RIGHT, fill=Y, padx=(0,10), pady=10)
chat_canvas.configure(yscrollcommand=scrollbar.set)

chat_frame = Frame(chat_canvas, bg="#07101d")
chat_canvas.create_window((0,0), window=chat_frame, anchor='nw')

def on_configure(event):
    chat_canvas.configure(scrollregion=chat_canvas.bbox('all'))

chat_frame.bind('<Configure>', on_configure)

# User Input Field
input_frame = Frame(root, bg="#0f172a")
input_frame.pack(fill='x', padx=14, pady=(10,14))
entry_box = Entry(input_frame, font=("Segoe UI", 16), bg="#111827", fg="white", insertbackground="white", bd=0, relief=FLAT)
entry_box.pack(side=LEFT, fill=X, expand=True, ipady=14, padx=(0,10))
entry_box.bind('<Return>', send_message)

send_button = Button(input_frame, text="Send", command=send_message, bg="#2563eb", fg="white", activebackground="#1d4ed8", font=("Segoe UI", 13, 'bold'), bd=0, padx=22, pady=12)
send_button.pack(side=RIGHT)
def add_typing_indicator():
    # Create a temporary bot bubble with animated dots
    container = Frame(chat_frame, bg=chat_frame['bg'])
    avatar_img = bot_icon_img.resize((44,44), Image.LANCZOS)
    avatar_tk = ImageTk.PhotoImage(avatar_img, master=root)
    _IMG_CACHE.append(avatar_tk)
    avatar_lbl = Label(container, image=avatar_tk, bg=chat_frame['bg'])
    avatar_lbl.pack(side=LEFT, padx=(0,8))

    dot_lbl = Label(container, text='Bot is typing', bg=chat_frame['bg'], fg='white', font=("Arial", 10))
    dot_lbl.pack(side=LEFT)
    container.pack(fill='x', pady=6, padx=10, anchor='w')

    # animate dots
    dots = ['', '.', '..', '...']
    idx = {'i':0}

    def tick():
        dot_lbl.config(text='Bot is typing' + dots[idx['i']])
        idx['i'] = (idx['i'] + 1) % len(dots)
        container._after_id = root.after(400, tick)

    tick()
    # return container as id
    return container

def remove_typing_indicator(container):
    try:
        root.after_cancel(getattr(container, '_after_id'))
    except Exception:
        pass
    container.destroy()

if __name__ == '__main__':
    root.mainloop()