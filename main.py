import tkinter as tk
import random

# --- 題目設定 ---
word_list_normal = ["apple", "banana", "cherry", "kiwi", "keyboard", "window"]
word_list_hard = [
    "Carry on",
    "Backfire up",
    "Brush up",
    "Zone out",
    "Ease off",
    "Play down",
]
word_list_nightmare = [
    "Knowledge is power.",
    "Practice makes perfect.",
    "Success requires sacrifice.",
    "Patience brings results.",
    "Confidence attracts opportunities.",
    "Dreams inspire action.",
]

# --- 全域變數 ---
current_word_list = word_list_normal
rounds = 5
current_answer = ""
score = 0
round_count = 0
time_limit = 5
remaining_time = 0
timer_id = None
time_list = []
total_chars_correct = 0

# --- 視窗初始化 ---
root = tk.Tk()
root.title("Speed Typing Challenge Pro")
root.geometry("600x700")
root.config(bg="#0c2340")

# --- UI 元件 ---
tk.Label(
    root,
    text="Speed Typing Challenge",
    font=("Arial", 24, "bold"),
    fg="white",
    bg="#0c2340",
).pack(pady=10)

# 設定區域
setup_frame = tk.Frame(root, bg="#0c2340")
setup_frame.pack()
tk.Label(
    setup_frame, text="Rounds:", font=("Arial", 14), fg="white", bg="#0c2340"
).grid(row=0, column=0)
entry_round = tk.Entry(setup_frame, font=("Arial", 14), width=5, justify="center")
entry_round.insert(0, "5")
entry_round.grid(row=0, column=1, padx=10)


def set_difficulty(level):
    global current_word_list, time_limit
    if level == "normal":
        current_word_list, time_limit = word_list_normal, 5
    elif level == "hard":
        current_word_list, time_limit = word_list_hard, 10
    else:
        current_word_list, time_limit = word_list_nightmare, 15
    for btn, l in [(btn_normal, "normal"), (btn_hard, "hard"), (btn_nm, "nightmare")]:
        btn.config(bg="#555" if level == l else "#333")


diff_frame = tk.Frame(root, bg="#0c2340")
diff_frame.pack(pady=10)
btn_normal = tk.Button(
    diff_frame,
    text="Normal",
    width=10,
    bg="#555",
    fg="white",
    command=lambda: set_difficulty("normal"),
)
btn_normal.grid(row=0, column=0, padx=2)
btn_hard = tk.Button(
    diff_frame,
    text="Hard",
    width=10,
    bg="#333",
    fg="white",
    command=lambda: set_difficulty("hard"),
)
btn_hard.grid(row=0, column=1, padx=2)
btn_nm = tk.Button(
    diff_frame,
    text="Nightmare",
    width=10,
    bg="#333",
    fg="white",
    command=lambda: set_difficulty("nightmare"),
)
btn_nm.grid(row=0, column=2, padx=2)

# 題目動態顯示區 (逐字變色用)
display_frame = tk.Frame(root, bg="#0c2340")
display_frame.pack(pady=30, padx=20)

time_label = tk.Label(
    root, text="Time: 0.0s", font=("Arial", 18, "bold"), fg="white", bg="#0c2340"
)
time_label.pack()

feedback_label = tk.Label(root, text="", font=("Arial", 16, "bold"), bg="#0c2340")
feedback_label.pack(pady=10)

entry = tk.Entry(root, font=("Arial", 20), justify="center", width=30)
entry.pack(pady=20)
entry.config(state="disabled")

# --- 動畫與視覺回饋 ---


def shake_widget(widget, distance=5, count=6):
    """讓元件左右抖動的動畫"""
    if count > 0:
        x_offset = distance if count % 2 == 0 else -distance
        widget.pack_configure(padx=20 + x_offset)
        root.after(50, lambda: shake_widget(widget, distance, count - 1))
    else:
        widget.pack_configure(padx=20)


def flash_background(color, original="#0c2340", count=2):
    """背景顏色閃爍回饋"""
    if count > 0:
        root.config(bg=color)
        root.after(100, lambda: flash_background(original, color, count - 1))
    else:
        root.config(bg=original)


# --- 遊戲邏輯 ---


def update_display(event=None):
    """即時比對輸入並更新顏色"""
    typed = entry.get()
    for widget in display_frame.winfo_children():
        widget.destroy()

    for i, char in enumerate(current_answer):
        color = "#888"  # 未打的部分
        if i < len(typed):
            color = "#44ff66" if typed[i] == char else "#ff4444"  # 對綠錯紅
        tk.Label(
            display_frame,
            text=char,
            font=("Courier", 32, "bold"),
            fg=color,
            bg="#0c2340",
        ).pack(side="left")

    # 打完長度自動檢查，不需按 Enter
    if len(typed) >= len(current_answer):
        check_answer()


def update_timer():
    global remaining_time, timer_id
    time_label.config(text=f"Time: {remaining_time:.1f}s")

    # 剩餘 2 秒變色提醒
    if remaining_time <= 2.0:
        time_label.config(fg="#ff4444")
    else:
        time_label.config(fg="white")

    if remaining_time <= 0:
        check_answer(timeout=True)
    else:
        remaining_time -= 0.1
        timer_id = root.after(100, update_timer)


def check_answer(timeout=False):
    global score, round_count, timer_id, time_list, total_chars_correct
    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

    typed = entry.get()
    used_time = time_limit - remaining_time
    time_list.append(max(0.5, used_time))

    # 判定與視覺回饋
    if not timeout and typed == current_answer:
        score += 1
        total_chars_correct += len(current_answer)
        feedback_label.config(text="✓ CORRECT!", fg="#44ff66")
        flash_background("#1a4a1a")  # 綠色閃爍
    else:
        feedback_label.config(text="✗ WRONG!", fg="#ff4444")
        flash_background("#4a1a1a")  # 紅色閃爍
        shake_widget(display_frame)  # 左右抖動

    entry.config(state="disabled")
    round_count += 1
    root.after(600, proceed_next)


def proceed_next():
    feedback_label.config(text="")
    if round_count >= rounds:
        end_game()
    else:
        new_question()


def new_question():
    global current_answer, remaining_time
    current_answer = random.choice(current_word_list)
    entry.config(state="normal")
    entry.delete(0, tk.END)
    entry.focus()
    remaining_time = time_limit
    update_display()
    update_timer()


def start_game():
    global score, round_count, rounds, time_list, total_chars_correct
    try:
        rounds = int(entry_round.get())
        if rounds <= 0:
            rounds = 5
    except:
        rounds = 5

    score, round_count, total_chars_correct = 0, 0, 0
    time_list = []

    btn_start.config(state="disabled", bg="#222")
    entry_round.config(state="disabled")
    new_question()


btn_start = tk.Button(
    root,
    text="START GAME",
    font=("Arial", 16, "bold"),
    bg="#555",
    fg="white",
    command=start_game,
)
btn_start.pack(pady=20)


def end_game():
    """修正後的結算畫面顯示"""
    for widget in display_frame.winfo_children():
        widget.destroy()

    tk.Label(
        display_frame,
        text="GAME COMPLETE",
        font=("Arial", 32, "bold"),
        fg="#44ff66",
        bg="#0c2340",
    ).pack(pady=10)

    entry.config(state="disabled")
    btn_start.config(state="normal", bg="#555")
    entry_round.config(state="normal")

    # 數據計算
    total_time_seconds = sum(time_list) if time_list else 0
    total_min = total_time_seconds / 60
    wpm = (total_chars_correct / 5) / total_min if total_min > 0 else 0
    avg_t = total_time_seconds / len(time_list) if time_list else 0
    accuracy = (score / rounds) * 100 if rounds > 0 else 0

    # 顯示分數與 WPM
    time_label.config(fg="white", text=f"Score: {score} / {rounds} ({accuracy:.1f}%)")
    feedback_label.config(
        text=f"Speed: {wpm:.1f} WPM | Avg Time: {avg_t:.2f}s", fg="#44ff66"
    )


# 綁定即時按鍵事件
entry.bind("<KeyRelease>", update_display)

root.mainloop()
