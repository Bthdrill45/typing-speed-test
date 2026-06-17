
import customtkinter as ctk
import tkinter as tk
import time
import random
from typing import List

from database import ScoreDatabase
from paragraphs import paragraphs


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class TypingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Monkeytype-inspired Typing Speed Test")
        self.geometry("1000x680")
        self.minsize(920, 600)

        self.database = ScoreDatabase()
        self.duration = 60
        self.start_time = 0.0
        self.elapsed_time = 0.0
        self.errors = 0
        self.characters_typed = 0
        self.test_active = False
        self.current_paragraph = ""

        self._build_interface()
        self._load_new_paragraph()

    def _build_interface(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        main_frame = ctk.CTkFrame(self, corner_radius=16)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_frame.grid_columnconfigure(0, weight=3)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)

        header_frame = ctk.CTkFrame(main_frame, corner_radius=12)
        header_frame.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=12, pady=(12, 8))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=2)

        title_label = ctk.CTkLabel(
            header_frame,
            text="Monkeytype-inspired Typing Test",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        title_label.grid(row=0, column=0, sticky="w", padx=12, pady=12)

        self.timer_selector = ctk.CTkOptionMenu(
            header_frame,
            values=["15","30","60","120"],
            command=self._set_timer_duration,
            fg_color="#2b2b2b",
            button_color="#3a3a3a",
            text_color="white",
        )
        self.timer_selector.set("60")
        self.timer_selector.grid(row=0, column=1, sticky="e", padx=12, pady=12)

        paragraph_frame = ctk.CTkFrame(main_frame, corner_radius=12)
        paragraph_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=8)
        paragraph_frame.grid_rowconfigure(1, weight=1)
        paragraph_frame.grid_columnconfigure(0, weight=1)

        paragraph_label = ctk.CTkLabel(
            paragraph_frame,
            text="Type the paragraph below:",
            anchor="w",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        paragraph_label.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.text_display = tk.Text(
            paragraph_frame,
            wrap="word",
            state="disabled",
            bg="#171717",
            fg="#e6e6e6",
            insertbackground="#ffffff",
            bd=0,
            highlightthickness=0,
            padx=16,
            pady=16,
            font=("Consolas", 18),
            spacing3=12,
        )
        self.text_display.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

        self.text_display.tag_configure("correct", foreground="#5bd76f")
        self.text_display.tag_configure("incorrect", foreground="#ff5d5d")
        self.text_display.tag_configure("current", background="#3a3a3a")
        self.text_display.tag_configure("normal", foreground="#e6e6e6")

        input_frame = ctk.CTkFrame(main_frame, corner_radius=12)
        input_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        input_frame.grid_columnconfigure(0, weight=1)

        self.typing_input = ctk.CTkEntry(
            input_frame,
            placeholder_text="Start typing here...",
            font=ctk.CTkFont(size=16),
            width=700,
        )
        self.typing_input.grid(row=0, column=0, sticky="ew", padx=(16, 8), pady=12)
        self.typing_input.bind("<KeyRelease>", self._on_key_release)
        self.typing_input.bind("<Return>", self._on_enter)

        self.restart_button = ctk.CTkButton(
            input_frame,
            text="Restart",
            width=120,
            command=self._restart_test,
        )
        self.restart_button.grid(row=0, column=1, sticky="e", padx=(0, 16), pady=12)

        stats_frame = ctk.CTkFrame(main_frame, corner_radius=12)
        stats_frame.grid(row=1, column=1, sticky="nsew", padx=12, pady=8)
        for row in range(6):
            stats_frame.grid_rowconfigure(row, weight=1)
        stats_frame.grid_columnconfigure(0, weight=1)

        stats_label = ctk.CTkLabel(
            stats_frame,
            text="Live Statistics",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        )
        stats_label.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.wpm_label = ctk.CTkLabel(stats_frame, text="WPM: 0", font=ctk.CTkFont(size=16))
        self.wpm_label.grid(row=1, column=0, sticky="w", padx=16, pady=8)

        self.accuracy_label = ctk.CTkLabel(stats_frame, text="Accuracy: 100%", font=ctk.CTkFont(size=16))
        self.accuracy_label.grid(row=2, column=0, sticky="w", padx=16, pady=8)

        self.characters_label = ctk.CTkLabel(stats_frame, text="Characters Typed: 0", font=ctk.CTkFont(size=16))
        self.characters_label.grid(row=3, column=0, sticky="w", padx=16, pady=8)

        self.errors_label = ctk.CTkLabel(stats_frame, text="Errors: 0", font=ctk.CTkFont(size=16))
        self.errors_label.grid(row=4, column=0, sticky="w", padx=16, pady=8)

        self.timer_progress = ctk.CTkProgressBar(stats_frame, width=200)
        self.timer_progress.set(1.0)
        self.timer_progress.grid(row=5, column=0, sticky="w", padx=16, pady=(8, 16))

        self.results_frame = ctk.CTkFrame(main_frame, corner_radius=12)
        self.results_frame.grid(row=2, column=1, sticky="nsew", padx=12, pady=(0, 12))
        self.results_frame.grid_columnconfigure(0, weight=1)
        for row in range(5):
            self.results_frame.grid_rowconfigure(row, weight=1)

        result_title = ctk.CTkLabel(
            self.results_frame,
            text="Results",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        )
        result_title.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.final_wpm_label = ctk.CTkLabel(self.results_frame, text="Final WPM: --", font=ctk.CTkFont(size=16))
        self.final_wpm_label.grid(row=1, column=0, sticky="w", padx=16, pady=8)

        self.final_accuracy_label = ctk.CTkLabel(self.results_frame, text="Final Accuracy: --", font=ctk.CTkFont(size=16))
        self.final_accuracy_label.grid(row=2, column=0, sticky="w", padx=16, pady=8)

        self.total_chars_label = ctk.CTkLabel(self.results_frame, text="Total Characters Typed: --", font=ctk.CTkFont(size=16))
        self.total_chars_label.grid(row=3, column=0, sticky="w", padx=16, pady=8)

        self.total_errors_label = ctk.CTkLabel(self.results_frame, text="Total Errors: --", font=ctk.CTkFont(size=16))
        self.total_errors_label.grid(row=4, column=0, sticky="w", padx=16, pady=8)

        self.time_taken_label = ctk.CTkLabel(self.results_frame, text="Time Taken: --", font=ctk.CTkFont(size=16))
        self.time_taken_label.grid(row=5, column=0, sticky="w", padx=16, pady=8)

    def _set_timer_duration(self, selected_value: str) -> None:
        self.duration = int(selected_value)
        self._reset_test_state()

    def _load_new_paragraph(self) -> None:
        self.current_paragraph = random.choice(paragraphs)
        self._render_paragraph()

    def _render_paragraph(self) -> None:
        self.text_display.config(state="normal")
        self.text_display.delete("1.0", tk.END)
        self.text_display.insert(tk.END, self.current_paragraph)
        self.text_display.tag_add("normal", "1.0", tk.END)
        self.text_display.config(state="disabled")

    def _on_key_release(self, event: tk.Event) -> None:
        if not self.test_active:
            self._start_test()

        typed_text = self.typing_input.get()
        self.characters_typed = len(typed_text)
        self.errors = 0

        self._render_paragraph()
        self._highlight_text(typed_text)
        self._update_stats(typed_text)

    def _on_enter(self, event: tk.Event) -> str:
        return "break"

    def _start_test(self) -> None:
        self.test_active = True
        self.start_time = time.time()
        self._countdown_timer()

    def _countdown_timer(self) -> None:
        if not self.test_active:
            return

        self.elapsed_time = time.time() - self.start_time
        remaining_time = max(self.duration - self.elapsed_time, 0)
        progress_value = remaining_time / self.duration
        self.timer_progress.set(progress_value)

        if remaining_time <= 0:
            self._end_test()
            return

        self.after(50, self._countdown_timer)

    def _highlight_text(self, typed_text: str) -> None:
        self.text_display.config(state="normal")
        self.text_display.delete("1.0", tk.END)
        self.text_display.insert(tk.END, self.current_paragraph)

        for index, char in enumerate(typed_text):
            expected_char = self.current_paragraph[index] if index < len(self.current_paragraph) else ""
            start_index = f"1.0 + {index} chars"
            end_index = f"1.0 + {index + 1} chars"

            if char == expected_char:
                self.text_display.tag_add("correct", start_index, end_index)
            else:
                self.text_display.tag_add("incorrect", start_index, end_index)
                self.errors += 1

        if typed_text:
            current_index = len(typed_text)
            start_index = f"1.0 + {current_index} chars"
            end_index = f"1.0 + {current_index + 1} chars"
            self.text_display.tag_add("current", start_index, end_index)

        self.text_display.config(state="disabled")

    def _update_stats(self, typed_text: str) -> None:
        elapsed_seconds = max(time.time() - self.start_time, 1)
        words_typed = len(typed_text.split())
        wpm = (words_typed / elapsed_seconds) * 60
        accuracy = self._calculate_accuracy(self.current_paragraph, typed_text)

        self.wpm_label.configure(text=f"WPM: {int(wpm)}")
        self.accuracy_label.configure(text=f"Accuracy: {accuracy:.2f}%")
        self.characters_label.configure(text=f"Characters Typed: {len(typed_text)}")
        self.errors_label.configure(text=f"Errors: {self.errors}")

    def _calculate_accuracy(self, reference: str, typed: str) -> float:
        if not reference:
            return 0.0

        correct_chars = sum(
            1 for expected, actual in zip(reference, typed) if expected == actual
        )
        return correct_chars / len(reference) * 100

    def _end_test(self) -> None:
        self.test_active = False
        self.typing_input.configure(state="disabled")

        final_text = self.typing_input.get()
        final_wpm = int((len(final_text.split()) / self.duration) * 60)
        final_accuracy = self._calculate_accuracy(self.current_paragraph, final_text)

        self.final_wpm_label.configure(text=f"Final WPM: {final_wpm}")
        self.final_accuracy_label.configure(text=f"Final Accuracy: {final_accuracy:.2f}%")
        self.total_chars_label.configure(text=f"Total Characters Typed: {len(final_text)}")
        self.total_errors_label.configure(text=f"Total Errors: {self.errors}")
        self.time_taken_label.configure(text=f"Time Taken: {self.duration} seconds")

        self.database.save_score(
            final_wpm,
            final_accuracy,
            len(final_text),
            self.errors,
            self.duration,
            self.duration,
        )

    def _restart_test(self) -> None:
        self._reset_test_state()
        self._load_new_paragraph()

    def _reset_test_state(self) -> None:
        self.test_active = False
        self.start_time = 0.0
        self.elapsed_time = 0.0
        self.errors = 0
        self.characters_typed = 0
        self.typing_input.configure(state="normal")
        self.typing_input.delete(0, tk.END)
        self.timer_progress.set(1.0)

        self.wpm_label.configure(text="WPM: 0")
        self.accuracy_label.configure(text="Accuracy: 100%")
        self.characters_label.configure(text="Characters Typed: 0")
        self.errors_label.configure(text="Errors: 0")
        self.final_wpm_label.configure(text="Final WPM: --")
        self.final_accuracy_label.configure(text="Final Accuracy: --")
        self.total_chars_label.configure(text="Total Characters Typed: --")
        self.total_errors_label.configure(text="Total Errors: --")
        self.time_taken_label.configure(text="Time Taken: --")
        self._render_paragraph()

    def destroy(self) -> None:
        self.database.close()
        super().destroy()
