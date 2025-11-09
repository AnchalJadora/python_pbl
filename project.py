#final most code complete project
import tkinter as tk
from tkinter import ttk, messagebox
import json, os, cv2, face_recognition
import numpy as np
import threading, time

# -------------------------- Files --------------------------
ADMIN_FILE = "admins.json"
STUDENT_FILE = "students.json"
QUIZ_FILE = "quizzes.json"
LEADERBOARD_FILE = "leaderboard.json"
FACE_DIR = "faces"

if not os.path.exists(FACE_DIR):
    os.makedirs(FACE_DIR)

# -------------------------- Colors --------------------------
BG_COLOR = "#0d1117"
CARD_COLOR = "#161b22"
TEXT_COLOR = "#ffffff"
BUTTON_COLOR = "#238636"
ENTRY_BG = "#21262d"

# -------------------------- Utility --------------------------
def load_data(file):
    if os.path.exists(file):
        with open(file, "r") as f:
            try:
                return json.load(f)
            except:
                return {}
    return {}

def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

def capture_face(username):
    """Capture one clear photo of student's face using webcam"""
    cap = cv2.VideoCapture(0)
    messagebox.showinfo("Face Capture", "Press 'SPACE' to capture your photo.")
    while True:
        ret, frame = cap.read()
        if not ret:
            messagebox.showerror("Error", "Camera not found!")
            break
        cv2.imshow("Face Capture - Press SPACE to Save", frame)
        key = cv2.waitKey(1)
        if key == 32:  # SPACE key
            file_path = os.path.join(FACE_DIR, f"{username}.jpg")
            cv2.imwrite(file_path, frame)
            messagebox.showinfo("Saved", f"Photo saved as {file_path}")
            break
        elif key == 27:  # ESC key
            break
    cap.release()
    cv2.destroyAllWindows()

def verify_face(username):
    """Verify if the current webcam frame matches the stored face"""
    file_path = os.path.join(FACE_DIR, f"{username}.jpg")
    if not os.path.exists(file_path):
        messagebox.showerror("Error", "No registered face found for this user.")
        return False

    try:
        known_image = face_recognition.load_image_file(file_path)
        known_encoding = face_recognition.face_encodings(known_image)[0]
    except Exception:
        messagebox.showerror("Error", "Unable to read stored face data.")
        return False

    cap = cv2.VideoCapture(0)
    messagebox.showinfo("Face Verification", "Align your face with camera — press 'Q' to verify.")
    verified = False

    while True:
        ret, frame = cap.read()
        if not ret:
            messagebox.showerror("Error", "Camera not found!")
            break
        cv2.imshow("Face Verification - Press Q when ready", frame)
        key = cv2.waitKey(1)
        if key == ord('q'):
            try:
                current_enc = face_recognition.face_encodings(frame)
                if len(current_enc) > 0:
                    match = face_recognition.compare_faces([known_encoding], current_enc[0])[0]
                    verified = match
                else:
                    messagebox.showwarning("Warning", "No face detected. Try again.")
            except Exception:
                messagebox.showerror("Error", "Error during face matching.")
            break

    cap.release()
    cv2.destroyAllWindows()
    return verified

# -------------------------- Main Class --------------------------
class QuizSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Quiz Management System")
        self.root.geometry("700x500")
        self.root.config(bg=BG_COLOR)
        self.show_main_menu()

    def clear_window(self):
        for w in self.root.winfo_children():
            w.destroy()

    # ---------------- Main Menu ----------------
    def show_main_menu(self):
        self.clear_window()
        tk.Label(self.root, text="Quiz Management System", font=("Arial", 22, "bold"),
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=30)
        ttk.Button(self.root, text="Admin Login (Create Quiz)", command=self.admin_login).pack(pady=10)
        ttk.Button(self.root, text="Student Registration", command=self.register_student).pack(pady=10)
        ttk.Button(self.root, text="Student Login & Take Quiz", command=self.student_login).pack(pady=10)
        ttk.Button(self.root, text="Leaderboard", command=self.view_leaderboard).pack(pady=10)
        ttk.Button(self.root, text="Help / Instructions", command=self.show_help).pack(pady=10)

    # ---------------- Admin Login ----------------
    def admin_login(self):
        self.clear_window()
        tk.Label(self.root, text="Admin Login", font=("Arial", 18, "bold"),
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=20)

        tk.Label(self.root, text="Username:", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        user = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR)
        user.pack()
        tk.Label(self.root, text="Password:", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        pwd = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR, show="*")
        pwd.pack()

        def verify():
            if user.get() == "admin" and pwd.get() == "admin123":
                self.create_quiz()
            else:
                messagebox.showerror("Error", "Invalid admin credentials")

        ttk.Button(self.root, text="Login", command=verify).pack(pady=10)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack()

    # ---------------- Create Quiz ----------------
    def create_quiz(self):
        self.clear_window()
        tk.Label(self.root, text="Create New Quiz", font=("Arial", 18, "bold"),
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=10)

        tk.Label(self.root, text="Quiz Code:", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        code = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR)
        code.pack(pady=5)

        tk.Label(self.root, text="Time per Question (in seconds):", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        timer = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR)
        timer.pack(pady=5)

        quiz_data = {}

        tk.Label(self.root, text="Question Text:", fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=5)
        q_text = tk.Text(self.root, height=3, width=50, bg=ENTRY_BG, fg=TEXT_COLOR)
        q_text.pack(pady=5)

        opts = []
        for i in range(4):
            tk.Label(self.root, text=f"Option {i+1}:", fg=TEXT_COLOR, bg=BG_COLOR).pack()
            o = tk.Entry(self.root, width=50, bg=ENTRY_BG, fg=TEXT_COLOR)
            o.pack(pady=3)
            opts.append(o)

        tk.Label(self.root, text="Correct Answer (1-4):", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        ans = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR)
        ans.pack(pady=3)

        def add_q():
            q = q_text.get("1.0", "end-1c").strip()
            a = ans.get().strip()
            if not q or a not in ["1", "2", "3", "4"]:
                messagebox.showerror("Error", "Invalid question or answer")
                return
            quiz_data[q] = {"options": [o.get() for o in opts], "answer": a}
            q_text.delete("1.0", "end")
            for o in opts: o.delete(0, "end")
            ans.delete(0, "end")
            messagebox.showinfo("Added", "Question added successfully")

        def save_q():
            q = q_text.get("1.0", "end-1c").strip()
            a = ans.get().strip()
            if q and a in ["1", "2", "3", "4"]:
                quiz_data[q] = {"options": [o.get() for o in opts], "answer": a}

            c = code.get().strip()
            if not c:
                messagebox.showerror("Error", "Enter quiz code")
                return
            allq = load_data(QUIZ_FILE)
            allq[c] = {"questions": quiz_data, "question_timer": int(timer.get() or 30)}
            save_data(QUIZ_FILE, allq)
            messagebox.showinfo("Saved", f"Quiz '{c}' saved successfully.")
            self.show_main_menu()

        ttk.Button(self.root, text="Add Question", command=add_q).pack(pady=5)
        ttk.Button(self.root, text="Save Quiz", command=save_q).pack(pady=5)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack(pady=5)

    # ---------------- Register Student ----------------
    def register_student(self):
        self.clear_window()
        tk.Label(self.root, text="Student Registration", font=("Arial", 18, "bold"),
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=10)
        fields = ["Name", "University", "DOB", "Username", "Password", "Security Question", "Security Answer"]
        entries = {}
        for f in fields:
            tk.Label(self.root, text=f + ":", fg=TEXT_COLOR, bg=BG_COLOR).pack()
            e = tk.Entry(self.root, width=40, bg=ENTRY_BG, fg=TEXT_COLOR)
            e.pack(pady=3)
            entries[f] = e

        def save_stu():
            uname = entries["Username"].get().strip()
            if not uname:
                messagebox.showerror("Error", "Enter username")
                return
            data = load_data(STUDENT_FILE)
            if uname in data:
                messagebox.showerror("Error", "Username already exists")
                return
            data[uname] = {f: e.get() for f, e in entries.items()}
            save_data(STUDENT_FILE, data)
            capture_face(uname)
            messagebox.showinfo("Success", "Registration successful!")
            self.show_main_menu()

        ttk.Button(self.root, text="Register & Capture Face", command=save_stu).pack(pady=10)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack()

    # ---------------- Student Login ----------------
    def student_login(self):
        self.clear_window()
        tk.Label(self.root, text="Student Login", font=("Arial", 18, "bold"),
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=10)

        tk.Label(self.root, text="Username:", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        u = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR)
        u.pack()

        tk.Label(self.root, text="Password:", fg=TEXT_COLOR, bg=BG_COLOR).pack()
        p = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR, show="*")
        p.pack()

        def verify():
            data = load_data(STUDENT_FILE)
            if u.get() in data and data[u.get()]["Password"] == p.get():
                if verify_face(u.get()):
                    messagebox.showinfo("Verified", "Face verification successful!")
                    self.security_check(u.get())
                else:
                    messagebox.showerror("Error", "Face not recognized. Try again.")
            else:
                messagebox.showerror("Error", "Invalid credentials")

        ttk.Button(self.root, text="Login", command=verify).pack(pady=10)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack()

    # ---------------- Security Check ----------------
    def security_check(self, uname):
        self.clear_window()
        data = load_data(STUDENT_FILE)
        tk.Label(self.root, text=data[uname]["Security Question"],
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=10)
        ans = tk.Entry(self.root, bg=ENTRY_BG, fg=TEXT_COLOR)
        ans.pack()

        def check():
            if ans.get().lower() == data[uname]["Security Answer"].lower():
                self.take_quiz(uname)
            else:
                messagebox.showerror("Error", "Incorrect answer")

        ttk.Button(self.root, text="Verify", command=check).pack(pady=10)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack()

    # ---------------- Take Quiz ----------------
    def take_quiz(self, uname):
        self.clear_window()
        quizzes = load_data(QUIZ_FILE)
        if not quizzes:
            messagebox.showinfo("Info", "No quizzes available yet")
            self.show_main_menu()
            return
        tk.Label(self.root, text="Select Quiz Code:", fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=5)
        quiz_var = tk.StringVar()
        quiz_menu = ttk.Combobox(self.root, textvariable=quiz_var, values=list(quizzes.keys()))
        quiz_menu.pack(pady=5)

        def start_quiz():
            code = quiz_var.get()
            if code not in quizzes:
                messagebox.showerror("Error", "Select valid quiz")
                return

            # ---- NEW FEATURE: Check if student already attempted this quiz ----
            leaderboard = load_data(LEADERBOARD_FILE)
            if code in leaderboard:
                for entry in leaderboard[code]:
                    if entry["username"] == uname:
                        messagebox.showwarning("Not Allowed", "You have already attempted this quiz!")
                        self.show_main_menu()
                        return
            # -------------------------------------------------------------------

            info = quizzes[code]
            self.run_quiz(uname, code, info["questions"], info["question_timer"])

        ttk.Button(self.root, text="Start Quiz", command=start_quiz).pack(pady=10)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack(pady=10)

    # ---------------- Run Quiz (with Timer) ----------------
    def run_quiz(self, uname, code, questions, time_per_question):
        q_list = list(questions.keys())
        idx, score = 0, 0
        timer_label = None
        stop_timer = False

        def show_q():
            nonlocal idx, score, timer_label, stop_timer
            if idx >= len(q_list):
                data = load_data(LEADERBOARD_FILE)
                if code not in data:
                    data[code] = []
                # ---- Prevent duplicate entry just in case ----
                if not any(s["username"] == uname for s in data[code]):
                    data[code].append({"username": uname, "score": score, "total": len(q_list)})
                    save_data(LEADERBOARD_FILE, data)
                messagebox.showinfo("Quiz Complete", f"Score: {score}/{len(q_list)}")
                self.show_main_menu()
                return

            self.clear_window()
            q = q_list[idx]
            tk.Label(self.root, text=f"Q{idx+1}: {q}", fg=TEXT_COLOR, bg=BG_COLOR, wraplength=600).pack(pady=10)

            choice = tk.StringVar()
            for i, opt in enumerate(questions[q]["options"], 1):
                ttk.Radiobutton(self.root, text=f"{i}. {opt}", value=str(i), variable=choice).pack(anchor="w", padx=100)

            timer_label = tk.Label(self.root, text=f"Time Left: {time_per_question} sec", fg="yellow", bg=BG_COLOR, font=("Arial", 12, "bold"))
            timer_label.pack(pady=10)

            def update_timer(t):
                nonlocal stop_timer
                for sec in range(t, 0, -1):
                    if stop_timer:
                        return
                    timer_label.config(text=f"Time Left: {sec} sec")
                    self.root.update()
                    time.sleep(1)
                if not stop_timer:
                    next_q()

            def next_q():
                nonlocal idx, score, stop_timer
                stop_timer = True
                if choice.get() == questions[q]["answer"]:
                    score += 1
                idx += 1
                show_q()

            stop_timer = False
            threading.Thread(target=update_timer, args=(time_per_question,), daemon=True).start()

            ttk.Button(self.root, text="Next", command=next_q).pack(pady=10)

        show_q()

    # ---------------- Leaderboard ----------------
    def view_leaderboard(self):
        self.clear_window()
        data = load_data(LEADERBOARD_FILE)
        if not data:
            tk.Label(self.root, text="No results yet", fg="gray", bg=BG_COLOR).pack(pady=10)
            ttk.Button(self.root, text="Back", command=self.show_main_menu).pack()
            return
        tk.Label(self.root, text="Select Quiz:", fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=5)
        quiz = tk.StringVar()
        menu = ttk.Combobox(self.root, textvariable=quiz, values=list(data.keys()))
        menu.pack(pady=5)
        def show_lb():
            self.clear_window()
            tk.Label(self.root, text=f"Leaderboard - {quiz.get()}", font=("Arial", 18, "bold"),
                     fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=10)
            scores = sorted(data[quiz.get()], key=lambda x: x["score"], reverse=True)
            for i, s in enumerate(scores, 1):
                tk.Label(self.root, text=f"{i}. {s['username']} - {s['score']}/{s['total']}",
                         fg=TEXT_COLOR, bg=BG_COLOR).pack()
            ttk.Button(self.root, text="Back", command=self.view_leaderboard).pack(pady=10)
        ttk.Button(self.root, text="View Leaderboard", command=show_lb).pack(pady=10)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack(pady=10)

    # ---------------- Help ----------------
    def show_help(self):
        self.clear_window()
        help_text = (
            "Welcome to the Quiz System!\n\n"
            "• Admin: Create quizzes.\n"
            "• Students: Register with photo.\n"
            "• Face verified during login.\n"
            "• Secure with security question.\n"
            "• Each question has a timer.\n"
            "• Leaderboard tracks scores.\n"
            "• A student can attempt each quiz only once.\n\n"
            "FOR HELP: anchaljadora@gmail.com"
        )
        tk.Label(self.root, text=help_text, fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=20)
        ttk.Button(self.root, text="Back", command=self.show_main_menu).pack(pady=10)


# ---------------- App Entry ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = QuizSystem(root)
    root.mainloop()
