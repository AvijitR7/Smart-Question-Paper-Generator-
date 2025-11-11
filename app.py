import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import PyPDF2
import re
import random
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.tag import pos_tag
import string
from sklearn.feature_extraction.text import TfidfVectorizer

# ---------------------------------------
# ✅ NLTK Downloads (updated for 2024+)
# ---------------------------------------
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('averaged_perceptron_tagger_eng', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)
nltk.download('words', quiet=True)


# =======================================
# ✨ Main Application Class
# =======================================
class QuestionPaperGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("📘 Smart Question Paper Generator")
        self.root.geometry("950x700")
        self.root.configure(bg="#0b132b")

        self.pdf_text = ""
        self.sentences = []
        self.key_terms = []

        self.create_style()
        self.create_widgets()

    # --------------------------------------
    # 🎨 Custom Styling
    # --------------------------------------
    def create_style(self):
        style = ttk.Style()
        style.theme_use('clam')

        style.configure(
            "Custom.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=8,
            background="#1c2541",
            foreground="white",
            borderwidth=0
        )
        style.map("Custom.TButton",
                  background=[("active", "#3a506b")],
                  foreground=[("active", "#ffffff")])

        style.configure(
            "Custom.TLabel",
            font=("Segoe UI", 11),
            background="#0b132b",
            foreground="white"
        )

        style.configure(
            "Custom.TRadiobutton",
            font=("Segoe UI", 10),
            background="#0b132b",
            foreground="white"
        )

    # --------------------------------------
    # 🧱 UI Layout
    # --------------------------------------
    def create_widgets(self):
        title_frame = tk.Frame(self.root, bg="#1c2541", height=80)
        title_frame.pack(fill="x")
        title_label = tk.Label(
            title_frame,
            text="📘 PDF Question Paper Generator",
            bg="#1c2541",
            fg="white",
            font=("Segoe UI", 18, "bold"),
        )
        title_label.pack(pady=20)

        main_frame = tk.Frame(self.root, bg="#0b132b", padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Button(
            main_frame,
            text="📂 Select PDF File",
            style="Custom.TButton",
            command=self.load_pdf
        ).grid(row=0, column=0, sticky="w", pady=10)

        self.file_label = ttk.Label(main_frame, text="No file selected", style="Custom.TLabel")
        self.file_label.grid(row=0, column=1, sticky="w", padx=10)

        ttk.Label(main_frame, text="Question Type:", style="Custom.TLabel").grid(row=1, column=0, sticky="w", pady=5)
        self.q_type = tk.StringVar(value="MCQ")
        q_frame = ttk.Frame(main_frame)
        q_frame.grid(row=1, column=1, sticky="w")

        ttk.Radiobutton(q_frame, text="Multiple Choice", variable=self.q_type, value="MCQ", style="Custom.TRadiobutton").pack(side="left")
        ttk.Radiobutton(q_frame, text="Fill in the Blanks", variable=self.q_type, value="Fill", style="Custom.TRadiobutton").pack(side="left", padx=10)
        ttk.Radiobutton(q_frame, text="Short Answer", variable=self.q_type, value="Short", style="Custom.TRadiobutton").pack(side="left", padx=10)
        ttk.Radiobutton(q_frame, text="Long Answer", variable=self.q_type, value="Long", style="Custom.TRadiobutton").pack(side="left", padx=10)

        ttk.Label(main_frame, text="Number of Questions:", style="Custom.TLabel").grid(row=2, column=0, sticky="w", pady=5)
        self.num_questions = tk.IntVar(value=5)
        spin = ttk.Spinbox(main_frame, from_=1, to=20, textvariable=self.num_questions, width=5)
        spin.grid(row=2, column=1, sticky="w")

        ttk.Button(
            main_frame,
            text="⚡ Generate Questions",
            style="Custom.TButton",
            command=self.generate_questions
        ).grid(row=3, column=0, columnspan=2, pady=20)

        self.result_text = tk.Text(main_frame, height=22, width=100, wrap="word",
                                   bg="#1c2541", fg="white", insertbackground="white", font=("Consolas", 10))
        self.result_text.grid(row=4, column=0, columnspan=2, pady=10)

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.result_text.yview)
        scrollbar.grid(row=4, column=2, sticky="ns")
        self.result_text.configure(yscrollcommand=scrollbar.set)

    # --------------------------------------
    # 📥 Load PDF
    # --------------------------------------
    def load_pdf(self):
        file_path = filedialog.askopenfilename(title="Select PDF File", filetypes=[("PDF files", "*.pdf")])
        if not file_path:
            return
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                self.pdf_text = "".join([page.extract_text() for page in reader.pages])
            self.pdf_text = self.clean_text(self.pdf_text)
            self.sentences = sent_tokenize(self.pdf_text)
            self.file_label.config(text=f"Loaded: {file_path.split('/')[-1]}")
            messagebox.showinfo("Success", "✅ PDF loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load PDF:\n{e}")

    # --------------------------------------
    # 🧹 Text Cleaning
    # --------------------------------------
    def clean_text(self, text):
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s\.\?\!]', ' ', text)
        return text.strip()

    # --------------------------------------
    # 🔍 Extract Key Terms
    # --------------------------------------
    def extract_key_terms(self, text, top_n=20):
        stop_words = set(stopwords.words("english"))
        words = word_tokenize(text.lower())
        words = [w for w in words if w not in stop_words and w not in string.punctuation]
        pos_tags = pos_tag(words)
        nouns = [word for word, pos in pos_tags if pos.startswith("NN")]

        if not nouns:
            return []
        try:
            vectorizer = TfidfVectorizer()
            tfidf_matrix = vectorizer.fit_transform([" ".join(nouns)])
            feature_names = vectorizer.get_feature_names_out()
            scores = tfidf_matrix.toarray()[0]
            top_terms = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
            return [term for term, _ in top_terms[:top_n]]
        except:
            from collections import Counter
            return [w for w, _ in Counter(nouns).most_common(top_n)]

    # --------------------------------------
    # 🧩 Question Generators
    # --------------------------------------
    def generate_mcq(self, sentence, key_terms):
        for term in key_terms:
            if term.lower() in sentence.lower():
                question = sentence.replace(term, "______")
                options = [term] + random.sample([t for t in key_terms if t != term], min(3, len(key_terms)-1))
                random.shuffle(options)
                return {'question': question, 'options': options, 'answer': term}
        return None

    def generate_fill_blank(self, sentence, key_terms):
        for term in key_terms:
            if term.lower() in sentence.lower():
                return {'question': sentence.replace(term, "______"), 'answer': term}
        return None

    def generate_short_answer(self, sentence):
        question_words = ["Explain", "Describe", "What is", "Why"]
        question = f"{random.choice(question_words)} {sentence.lower()}?"
        return {'question': question, 'answer': sentence}

    def generate_long_answer(self, sentence, key_terms):
        """Generate a long descriptive question."""
        if not key_terms:
            return None
        topic = random.choice(key_terms)
        prompts = [
            f"Discuss in detail about {topic}.",
            f"Explain the concept of {topic} with examples.",
            f"Write a detailed note on {topic}.",
            f"How does {topic} impact the subject discussed in the text?",
            f"Elaborate on the importance of {topic} in context."
        ]
        return {'question': random.choice(prompts)}  # 👈 Removed 'answer'

    # --------------------------------------
    # ⚡ Generate Questions
    # --------------------------------------
    def generate_questions(self):
        if not self.pdf_text:
            messagebox.showwarning("Warning", "⚠️ Please load a PDF first!")
            return

        try:
            num_q = self.num_questions.get()
            q_type = self.q_type.get()
            self.key_terms = self.extract_key_terms(self.pdf_text)

            if not self.key_terms:
                messagebox.showwarning("Warning", "No key terms extracted from document.")
                return

            questions, generated = [], 0
            shuffled_sentences = self.sentences.copy()
            random.shuffle(shuffled_sentences)

            for s in shuffled_sentences:
                if generated >= num_q:
                    break
                q = None
                if q_type == "MCQ":
                    q = self.generate_mcq(s, self.key_terms)
                elif q_type == "Fill":
                    q = self.generate_fill_blank(s, self.key_terms)
                elif q_type == "Short":
                    q = self.generate_short_answer(s)
                elif q_type == "Long":
                    q = self.generate_long_answer(s, self.key_terms)

                if q:
                    questions.append(q)
                    generated += 1

            # Display Results
            self.result_text.delete(1.0, tk.END)
            if questions:
                self.result_text.insert(tk.END, f"✨ Generated {len(questions)} {q_type} Questions ✨\n\n")
                for i, q in enumerate(questions, 1):
                    self.result_text.insert(tk.END, f"Q{i}. {q['question']}\n", "question")
                    if q_type == "MCQ":
                        for j, opt in enumerate(q["options"]):
                            self.result_text.insert(tk.END, f"   {chr(65+j)}. {opt}\n")
                        self.result_text.insert(tk.END, f"   ✅ Answer: {q['answer']}\n\n")
                    elif q_type in ["Fill", "Short"]:
                        self.result_text.insert(tk.END, f"   ✅ Answer: {q['answer']}\n\n")
                    # 👇 Long Answer type shows question only — no answer
                    elif q_type == "Long":
                        self.result_text.insert(tk.END, "\n")
            else:
                self.result_text.insert(tk.END, "No questions could be generated. Try another document.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate questions:\n{str(e)}")


# =======================================
# 🚀 Run Application
# =======================================
if __name__ == "__main__":
    root = tk.Tk()
    app = QuestionPaperGenerator(root)
    root.mainloop()
