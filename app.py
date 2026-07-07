import os
import sys
import random
import csv
from datetime import datetime
from tkinter import filedialog
import customtkinter

# Import the core cipher logic
from cipher import CaesarCipher

# Set appearance mode and default color theme
customtkinter.set_appearance_mode("dark")
customtkinter.set_default_color_theme("blue")

# Theme colors (Light, Dark)
BG_COLOR = ("#F8FAFC", "#0F172A")
CARD_COLOR = ("#F1F5F9", "#1E293B")
PRIMARY_COLOR = ("#2563EB", "#3B82F6")
PRIMARY_HOVER = ("#1D4ED8", "#2563EB")
SUCCESS_COLOR = ("#16A34A", "#22C55E")
DANGER_COLOR = ("#DC2626", "#EF4444")
DANGER_HOVER = ("#B91C1C", "#DC2626")
TEXT_COLOR = ("#0F172A", "#FFFFFF")
TEXT_MUTED = ("#64748B", "#94A3B8")


class CustomDialog(customtkinter.CTkToplevel):
    """
    A custom, premium dialog window styled consistently with the application theme.
    """

    def __init__(self, parent, title, message, width=420, height=350):
        super().__init__(parent)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        self.configure(fg_color=BG_COLOR)

        # Center the dialog on parent window
        self.transient(parent)
        self.grab_set()

        # Title Label
        title_label = customtkinter.CTkLabel(
            self,
            text=title,
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=18, weight="bold"),
        )
        title_label.pack(pady=(15, 10))

        # Textbox for dialog contents
        self.textbox = customtkinter.CTkTextbox(
            self,
            width=width - 40,
            height=height - 120,
            fg_color=CARD_COLOR,
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            wrap="word",
        )
        self.textbox.pack(padx=20, pady=5)
        self.textbox.insert("1.0", message)
        self.textbox.configure(state="disabled")

        # Close Button
        close_btn = customtkinter.CTkButton(
            self,
            text="Close",
            width=120,
            fg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=customtkinter.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            command=self.destroy,
        )
        close_btn.pack(pady=(10, 15))


class CipherApp(customtkinter.CTk):
    """
    Main application class for Caesar Cipher Encryptor.
    Integrates the UI layout with the cryptographic logic and file operations.
    """

    def __init__(self):
        super().__init__()

        # Configure Main Window
        self.title("Caesar Cipher Encryptor")
        self.geometry("1100x700")
        self.minsize(950, 600)
        self.configure(fg_color=BG_COLOR)

        # Set window icon if available
        self._load_icon()

        # Initialize Data State
        self.history = []
        self._status_reset_id = None

        # Setup Layout
        self._configure_grid()
        self._create_sidebar()
        self._create_main_content()
        self._create_status_bar()

        # Setup Keyboard Shortcuts
        self._bind_shortcuts()

        # Show initial status
        self.show_status("Ready", "ready")

    def _load_icon(self):
        """
        Attempts to load the application window icon.
        """
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

    def _configure_grid(self):
        """
        Configure responsiveness of the root window.
        """
        self.columnconfigure(0, weight=0, minsize=280)  # Sidebar
        self.columnconfigure(1, weight=1)  # Main Content
        self.rowconfigure(0, weight=1)  # Primary Panels
        self.rowconfigure(1, weight=0)  # Status Bar

    def _create_sidebar(self):
        """
        Create the left sidebar containing utility settings, history, and action shortcuts.
        """
        sidebar = customtkinter.CTkFrame(
            self, fg_color=CARD_COLOR, corner_radius=0, width=280
        )
        sidebar.grid(row=0, column=0, rowspan=2, sticky="ns")
        sidebar.columnconfigure(0, weight=1)
        sidebar.rowconfigure(3, weight=1)  # Make history frame expandable

        # App Brand Header
        brand_frame = customtkinter.CTkFrame(sidebar, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=20, pady=25, sticky="ew")

        brand_logo = customtkinter.CTkLabel(
            brand_frame, text="🔐", font=customtkinter.CTkFont(size=32)
        )
        brand_logo.pack(side="left", padx=(0, 10))

        brand_title = customtkinter.CTkLabel(
            brand_frame,
            text="Caesar Cipher",
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=20, weight="bold"),
        )
        brand_title.pack(side="left")

        # Section: File Operations
        file_frame = customtkinter.CTkFrame(sidebar, fg_color="transparent")
        file_frame.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="ew")

        file_label = customtkinter.CTkLabel(
            file_frame,
            text="FILE OPERATIONS",
            text_color=TEXT_MUTED,
            font=customtkinter.CTkFont(family="Segoe UI", size=10, weight="bold"),
        )
        file_label.pack(anchor="w", pady=(0, 8))

        btn_open = customtkinter.CTkButton(
            file_frame,
            text="📁 Open Text File",
            fg_color=("#E2E8F0", "#334155"),
            hover_color=("#CBD5E1", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            anchor="w",
            corner_radius=8,
            command=self.open_text_file,
        )
        btn_open.pack(fill="x", pady=4)

        btn_save = customtkinter.CTkButton(
            file_frame,
            text="💾 Save Output",
            fg_color=("#E2E8F0", "#334155"),
            hover_color=("#CBD5E1", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            anchor="w",
            corner_radius=8,
            command=self.save_output_file,
        )
        btn_save.pack(fill="x", pady=4)

        # Section: History Panel
        history_frame = customtkinter.CTkFrame(sidebar, fg_color="transparent")
        history_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")

        # Wrap History list inside row 3 of sidebar so it dynamically grows
        history_label = customtkinter.CTkLabel(
            sidebar,
            text="HISTORY LOG",
            text_color=TEXT_MUTED,
            font=customtkinter.CTkFont(family="Segoe UI", size=10, weight="bold"),
        )
        history_label.grid(row=2, column=0, padx=20, pady=(10, 2), sticky="w")

        # Scrollable container for history items
        self.history_scroll_frame = customtkinter.CTkScrollableFrame(
            sidebar,
            fg_color=BG_COLOR,
            corner_radius=8,
            scrollbar_button_color=("#94A3B8", "#475569"),
        )
        self.history_scroll_frame.grid(
            row=3, column=0, padx=20, pady=(5, 10), sticky="nsew"
        )

        # History Actions
        hist_btn_frame = customtkinter.CTkFrame(sidebar, fg_color="transparent")
        hist_btn_frame.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
        hist_btn_frame.columnconfigure(0, weight=1)
        hist_btn_frame.columnconfigure(1, weight=1)

        btn_export_hist = customtkinter.CTkButton(
            hist_btn_frame,
            text="📊 Export CSV",
            fg_color="transparent",
            hover_color=("#E2E8F0", "#334155"),
            text_color=PRIMARY_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=11, weight="bold"),
            border_width=1,
            border_color=PRIMARY_COLOR,
            corner_radius=8,
            command=self.export_history,
        )
        btn_export_hist.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        btn_clear_hist = customtkinter.CTkButton(
            hist_btn_frame,
            text="🗑️ Clear",
            fg_color="transparent",
            hover_color=("#FEE2E2", "#450A0A"),
            text_color=DANGER_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=11, weight="bold"),
            border_width=1,
            border_color=DANGER_COLOR,
            corner_radius=8,
            command=self.clear_history,
        )
        btn_clear_hist.grid(row=0, column=1, padx=(4, 0), sticky="ew")

        # Populate initial empty message
        self.update_history_ui()

        # Section: App Utilities (Theme Switch, Help, About)
        util_frame = customtkinter.CTkFrame(sidebar, fg_color="transparent")
        util_frame.grid(row=5, column=0, padx=20, pady=(0, 25), sticky="ew")

        # Theme Switch toggle
        self.theme_var = customtkinter.BooleanVar(value=True)  # True = Dark, False = Light
        self.theme_switch = customtkinter.CTkSwitch(
            util_frame,
            text="Dark Theme",
            variable=self.theme_var,
            onvalue=True,
            offvalue=False,
            command=self.toggle_theme,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            progress_color=PRIMARY_COLOR,
            text_color=TEXT_COLOR,
        )
        self.theme_switch.pack(anchor="w", pady=8)

        # Help / About buttons side by side
        help_btn_frame = customtkinter.CTkFrame(util_frame, fg_color="transparent")
        help_btn_frame.pack(fill="x", pady=(5, 0))
        help_btn_frame.columnconfigure(0, weight=1)
        help_btn_frame.columnconfigure(1, weight=1)

        btn_help = customtkinter.CTkButton(
            help_btn_frame,
            text="❓ Help",
            fg_color=("#E2E8F0", "#334155"),
            hover_color=("#CBD5E1", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=28,
            command=self.show_help,
        )
        btn_help.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        btn_about = customtkinter.CTkButton(
            help_btn_frame,
            text="ℹ️ About",
            fg_color=("#E2E8F0", "#334155"),
            hover_color=("#CBD5E1", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=11),
            corner_radius=6,
            height=28,
            command=self.show_about,
        )
        btn_about.grid(row=0, column=1, padx=(4, 0), sticky="ew")

    def _create_main_content(self):
        """
        Create the main right panel containing inputs, cipher controls, progress bars, and outputs.
        """
        self.main_container = customtkinter.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, padx=25, pady=(25, 10), sticky="nsew")
        self.main_container.columnconfigure(0, weight=1)
        self.main_container.rowconfigure(0, weight=1)  # Input Frame
        self.main_container.rowconfigure(1, weight=0)  # Control Frame
        self.main_container.rowconfigure(2, weight=1)  # Output Frame

        # ---------------- INPUT TEXT PANEL ----------------
        input_panel = customtkinter.CTkFrame(self.main_container, fg_color=CARD_COLOR, corner_radius=12)
        input_panel.grid(row=0, column=0, pady=(0, 12), sticky="nsew")
        input_panel.columnconfigure(0, weight=1)
        input_panel.rowconfigure(1, weight=1)

        # Header with character count
        input_header = customtkinter.CTkFrame(input_panel, fg_color="transparent")
        input_header.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="ew")
        input_header.columnconfigure(1, weight=1)

        input_title = customtkinter.CTkLabel(
            input_header,
            text="Input Message",
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=15, weight="bold"),
        )
        input_title.grid(row=0, column=0, sticky="w")

        self.input_char_label = customtkinter.CTkLabel(
            input_header,
            text="Characters: 0",
            text_color=TEXT_MUTED,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
        )
        self.input_char_label.grid(row=0, column=1, sticky="e")

        # Large Text Box for plaintext entry
        self.input_textbox = customtkinter.CTkTextbox(
            input_panel,
            fg_color=BG_COLOR,
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=13),
            wrap="word",
            border_width=1,
            border_color=("#CBD5E1", "#334155"),
            corner_radius=8,
        )
        self.input_textbox.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="nsew")
        self.input_textbox.bind("<KeyRelease>", self.update_char_count)

        # ---------------- CONTROLS & SHIFT PANEL ----------------
        controls_panel = customtkinter.CTkFrame(self.main_container, fg_color=CARD_COLOR, corner_radius=12)
        controls_panel.grid(row=1, column=0, pady=0, sticky="ew")
        controls_panel.columnconfigure(0, weight=1)

        # Inner container for spacing
        controls_inner = customtkinter.CTkFrame(controls_panel, fg_color="transparent")
        controls_inner.pack(fill="x", padx=20, pady=15)
        controls_inner.columnconfigure(0, weight=0)  # Shift Value label
        controls_inner.columnconfigure(1, weight=0)  # Shift input + random generator
        controls_inner.columnconfigure(2, weight=1)  # Button controls

        # Shift Configuration Group
        shift_group = customtkinter.CTkFrame(controls_inner, fg_color="transparent")
        shift_group.grid(row=0, column=0, padx=(0, 15), sticky="w")

        shift_title = customtkinter.CTkLabel(
            shift_group,
            text="Shift Value:",
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=13, weight="bold"),
        )
        shift_title.pack(side="left", padx=(0, 8))

        # Shift Input Entry validation
        validation_cmd = (self.register(self._validate_shift_input), "%P")
        self.shift_var = customtkinter.StringVar(value="3")

        self.shift_entry = customtkinter.CTkEntry(
            shift_group,
            textvariable=self.shift_var,
            width=65,
            height=34,
            validate="key",
            validatecommand=validation_cmd,
            fg_color=BG_COLOR,
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=13, weight="bold"),
            justify="center",
            border_width=1,
            border_color=("#CBD5E1", "#334155"),
            corner_radius=8,
        )
        self.shift_entry.pack(side="left", padx=(0, 5))

        # Random Shift Button
        btn_random = customtkinter.CTkButton(
            shift_group,
            text="🎲 Random",
            width=90,
            height=34,
            fg_color=("#CBD5E1", "#334155"),
            hover_color=("#94A3B8", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            corner_radius=8,
            command=self.generate_random_shift,
        )
        btn_random.pack(side="left")

        # Action Buttons Group (Grid Layout)
        actions_group = customtkinter.CTkFrame(controls_inner, fg_color="transparent")
        actions_group.grid(row=0, column=2, sticky="e")

        self.btn_encrypt = customtkinter.CTkButton(
            actions_group,
            text="🔐 Encrypt",
            width=100,
            height=34,
            fg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=customtkinter.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            command=lambda: self.run_cipher_animation("encrypt"),
        )
        self.btn_encrypt.pack(side="left", padx=4)

        self.btn_decrypt = customtkinter.CTkButton(
            actions_group,
            text="🔓 Decrypt",
            width=100,
            height=34,
            fg_color=DANGER_COLOR,
            hover_color=DANGER_HOVER,
            text_color="#FFFFFF",
            font=customtkinter.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            command=lambda: self.run_cipher_animation("decrypt"),
        )
        self.btn_decrypt.pack(side="left", padx=4)

        btn_swap = customtkinter.CTkButton(
            actions_group,
            text="🔄 Swap",
            width=80,
            height=34,
            fg_color=("#E2E8F0", "#334155"),
            hover_color=("#CBD5E1", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            corner_radius=8,
            command=self.swap_fields,
        )
        btn_swap.pack(side="left", padx=4)

        btn_copy = customtkinter.CTkButton(
            actions_group,
            text="📋 Copy Output",
            width=110,
            height=34,
            fg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=customtkinter.CTkFont(family="Segoe UI", size=12, weight="bold"),
            corner_radius=8,
            command=self.copy_output,
        )
        btn_copy.pack(side="left", padx=4)

        btn_clear = customtkinter.CTkButton(
            actions_group,
            text="🧹 Clear",
            width=80,
            height=34,
            fg_color=("#E2E8F0", "#334155"),
            hover_color=("#CBD5E1", "#475569"),
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
            corner_radius=8,
            command=self.clear_fields,
        )
        btn_clear.pack(side="left", padx=(4, 0))

        # Modern visual loading indicator (Progress Bar)
        self.progress_bar = customtkinter.CTkProgressBar(
            self.main_container,
            height=3,
            progress_color=PRIMARY_COLOR,
        )
        # We start with it hidden, it will display during cipher operations
        self.progress_bar.set(0)

        # ---------------- OUTPUT TEXT PANEL ----------------
        output_panel = customtkinter.CTkFrame(self.main_container, fg_color=CARD_COLOR, corner_radius=12)
        output_panel.grid(row=2, column=0, pady=(12, 0), sticky="nsew")
        output_panel.columnconfigure(0, weight=1)
        output_panel.rowconfigure(1, weight=1)

        # Header with character count
        output_header = customtkinter.CTkFrame(output_panel, fg_color="transparent")
        output_header.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="ew")
        output_header.columnconfigure(1, weight=1)

        output_title = customtkinter.CTkLabel(
            output_header,
            text="Output Result",
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=15, weight="bold"),
        )
        output_title.grid(row=0, column=0, sticky="w")

        self.output_char_label = customtkinter.CTkLabel(
            output_header,
            text="Characters: 0",
            text_color=TEXT_MUTED,
            font=customtkinter.CTkFont(family="Segoe UI", size=12),
        )
        self.output_char_label.grid(row=0, column=1, sticky="e")

        # Large Read-only Text Box for output
        self.output_textbox = customtkinter.CTkTextbox(
            output_panel,
            fg_color=BG_COLOR,
            text_color=TEXT_COLOR,
            font=customtkinter.CTkFont(family="Segoe UI", size=13),
            wrap="word",
            border_width=1,
            border_color=("#CBD5E1", "#334155"),
            corner_radius=8,
        )
        self.output_textbox.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="nsew")
        self.output_textbox.configure(state="disabled")

    def _create_status_bar(self):
        """
        Create the bottom status bar for user feedback messages.
        """
        self.status_frame = customtkinter.CTkFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=0,
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        self.status_frame.grid(row=1, column=1, sticky="ew")

        self.status_label = customtkinter.CTkLabel(
            self.status_frame,
            text="Status: Ready",
            text_color=TEXT_MUTED,
            font=customtkinter.CTkFont(family="Segoe UI", size=11, weight="bold"),
        )
        self.status_label.pack(side="left", padx=15, pady=8)

    def _bind_shortcuts(self):
        """
        Bind user keyboard actions to triggers.
        """
        # Ctrl + Enter -> Encrypt
        self.bind("<Control-Return>", lambda event: self.run_cipher_animation("encrypt"))
        # Ctrl + Shift + Enter -> Decrypt
        self.bind("<Control-Shift-Return>", lambda event: self.run_cipher_animation("decrypt"))
        # Ctrl + C -> Custom Copy Handler
        self.bind("<Control-c>", self.handle_ctrl_c)

    def _validate_shift_input(self, value):
        """
        Validates shift value. Allows numbers, empty string, or negative signs only.
        """
        if value == "" or value == "-":
            return True
        try:
            int(value)
            return True
        except ValueError:
            return False

    def generate_random_shift(self):
        """
        Generates a random shift integer between -100 and 100.
        """
        shift = random.randint(-100, 100)
        self.shift_var.set(str(shift))
        self.show_status(f"Generated random shift: {shift}", "info")

    def run_cipher_animation(self, operation):
        """
        Executes a brief smooth progress animation before applying cipher logic.
        """
        # Validate shift input first
        shift = self.get_shift_value()
        if shift is None:
            return

        input_text = self.input_textbox.get("1.0", "end-1c")
        if not input_text:
            self.show_status("Error: Input message is empty", "danger")
            return

        # Show the progress bar and disable operations
        self.progress_bar.grid(row=1, column=0, pady=(6, 6), sticky="ew")
        self.progress_bar.set(0)
        self.btn_encrypt.configure(state="disabled")
        self.btn_decrypt.configure(state="disabled")

        # Step animation values
        def anim_step(progress):
            if progress <= 1.0:
                self.progress_bar.set(progress)
                # Next step in 35ms (~300ms total animation duration)
                self.after(35, lambda: anim_step(progress + 0.12))
            else:
                # Cleanup UI state
                self.progress_bar.grid_remove()
                self.btn_encrypt.configure(state="normal")
                self.btn_decrypt.configure(state="normal")

                # Perform actual processing
                if operation == "encrypt":
                    self.perform_encryption(input_text, shift)
                else:
                    self.perform_decryption(input_text, shift)

        anim_step(0.0)

    def perform_encryption(self, text, shift):
        """
        Performs encryption and logs/shows results.
        """
        encrypted_text = CaesarCipher.encrypt(text, shift)
        self._update_output(encrypted_text)
        self.add_to_history("Encrypt", shift, text, encrypted_text)
        self.show_status("Encryption successful!", "success")

    def perform_decryption(self, text, shift):
        """
        Performs decryption and logs/shows results.
        """
        decrypted_text = CaesarCipher.decrypt(text, shift)
        self._update_output(decrypted_text)
        self.add_to_history("Decrypt", shift, text, decrypted_text)
        self.show_status("Decryption successful!", "success")

    def _update_output(self, text):
        """
        Helper to write text into the read-only output box.
        """
        self.output_textbox.configure(state="normal")
        self.output_textbox.delete("1.0", "end")
        self.output_textbox.insert("1.0", text)
        self.output_textbox.configure(state="disabled")
        self.update_output_char_count()

    def get_shift_value(self):
        """
        Retrieves the shift integer, displaying an error status if invalid.
        """
        val_str = self.shift_var.get().strip()
        if not val_str or val_str == "-":
            self.show_status("Error: Please enter a shift integer", "danger")
            return None
        try:
            return int(val_str)
        except ValueError:
            self.show_status("Error: Shift value must be an integer", "danger")
            return None

    def swap_fields(self):
        """
        Swaps contents of the input and output boxes.
        """
        input_text = self.input_textbox.get("1.0", "end-1c")
        output_text = self.output_textbox.get("1.0", "end-1c")

        # Set input field
        self.input_textbox.delete("1.0", "end")
        self.input_textbox.insert("1.0", output_text)

        # Set output field
        self._update_output(input_text)

        # Update character labels
        self.update_char_count()
        self.update_output_char_count()
        self.show_status("Swapped fields", "info")

    def copy_output(self):
        """
        Copies output textbox content to the clipboard.
        """
        output_text = self.output_textbox.get("1.0", "end-1c")
        if not output_text:
            self.show_status("Nothing to copy", "danger")
            return

        self.clipboard_clear()
        self.clipboard_append(output_text)
        self.update()  # Update clipboard owner state
        self.show_status("Copied output to clipboard!", "success")

    def clear_fields(self):
        """
        Resets input, output, and shift fields.
        """
        self.input_textbox.delete("1.0", "end")
        self._update_output("")
        self.shift_var.set("3")
        self.update_char_count()
        self.update_output_char_count()
        self.show_status("Cleared fields", "info")

    def update_char_count(self, event=None):
        """
        Updates live character counter for input box.
        """
        text = self.input_textbox.get("1.0", "end-1c")
        self.input_char_label.configure(text=f"Characters: {len(text)}")

    def update_output_char_count(self):
        """
        Updates live character counter for output box.
        """
        text = self.output_textbox.get("1.0", "end-1c")
        self.output_char_label.configure(text=f"Characters: {len(text)}")

    def handle_ctrl_c(self, event=None):
        """
        Ensures standard copying works for input, but defaults globally to copying output.
        """
        focused_widget = self.focus_get()

        # If user has a selection in input textbox, run default OS behavior
        if focused_widget == self.input_textbox:
            try:
                if self.input_textbox.tag_ranges("sel"):
                    return None
            except Exception:
                pass

        # Otherwise copy output textbox text
        self.copy_output()
        return "break"  # Intercept/halt normal event bubbling

    def show_status(self, message, message_type="info"):
        """
        Updates the bottom status text with color highlights. Resets to 'Ready' after a timeout.
        """
        if hasattr(self, "_status_reset_id") and self._status_reset_id:
            self.after_cancel(self._status_reset_id)
            self._status_reset_id = None

        color_map = {
            "success": SUCCESS_COLOR,
            "danger": DANGER_COLOR,
            "info": PRIMARY_COLOR,
            "ready": TEXT_MUTED,
        }

        color = color_map.get(message_type, TEXT_MUTED)
        self.status_label.configure(text=f"Status: {message}", text_color=color)

        if message_type != "ready":
            self._status_reset_id = self.after(
                4000, lambda: self.show_status("Ready", "ready")
            )

    def open_text_file(self):
        """
        Opens file dialog, reads selected text file, and imports it to input.
        """
        filepath = filedialog.askopenfilename(
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            title="Import Message File",
        )
        if not filepath:
            return

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
                self.input_textbox.delete("1.0", "end")
                self.input_textbox.insert("1.0", content)
                self.update_char_count()
                self.show_status("File imported successfully!", "success")
        except Exception as e:
            self.show_status(f"Import Error: {str(e)}", "danger")

    def save_output_file(self):
        """
        Opens file dialog and saves output text.
        """
        output_text = self.output_textbox.get("1.0", "end-1c")
        if not output_text:
            self.show_status("Error: Output text is empty", "danger")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            title="Export Cipher Output",
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", encoding="utf-8") as file:
                file.write(output_text)
                self.show_status("Output exported successfully!", "success")
        except Exception as e:
            self.show_status(f"Export Error: {str(e)}", "danger")

    # ---------------- HISTORY LOGIC ----------------

    def add_to_history(self, operation, shift, input_text, output_text):
        """
        Adds a cipher operations run details to the history trace.
        """
        # Truncate newlines for history preview spacing
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "operation": operation,
            "shift": shift,
            "input": input_text,
            "output": output_text,
        }
        self.history.insert(0, entry)
        if len(self.history) > 40:  # Keep list light
            self.history.pop()

        self.update_history_ui()

    def update_history_ui(self):
        """
        Redraws the history scrolling frame cards.
        """
        # Clear existing entries
        for child in self.history_scroll_frame.winfo_children():
            child.destroy()

        if not self.history:
            empty_lbl = customtkinter.CTkLabel(
                self.history_scroll_frame,
                text="No actions logged yet.",
                text_color=TEXT_MUTED,
                font=customtkinter.CTkFont(family="Segoe UI", size=12, slant="italic"),
            )
            empty_lbl.pack(pady=20)
            return

        for index, item in enumerate(self.history):
            card = customtkinter.CTkFrame(
                self.history_scroll_frame,
                fg_color=BG_COLOR,
                corner_radius=8,
                border_width=1,
                border_color=("#E2E8F0", "#334155"),
            )
            card.pack(fill="x", padx=4, pady=4)
            card.columnconfigure(0, weight=1)

            # Details text
            card_title = f"{item['operation']} (Shift {item['shift']})"
            lbl_title = customtkinter.CTkLabel(
                card,
                text=f"[{item['timestamp']}] {card_title}",
                font=customtkinter.CTkFont(family="Segoe UI", size=10, weight="bold"),
                text_color=TEXT_COLOR,
                anchor="w",
            )
            lbl_title.grid(row=0, column=0, padx=8, pady=(4, 0), sticky="w")

            # Input preview text
            preview = item["input"].replace("\n", " ")
            if len(preview) > 22:
                preview = preview[:22] + "..."

            lbl_prev = customtkinter.CTkLabel(
                card,
                text=preview,
                font=customtkinter.CTkFont(family="Segoe UI", size=10),
                text_color=TEXT_MUTED,
                anchor="w",
            )
            lbl_prev.grid(row=1, column=0, padx=8, pady=(0, 4), sticky="w")

            # Load / Delete buttons container
            btn_box = customtkinter.CTkFrame(card, fg_color="transparent")
            btn_box.grid(row=0, column=1, rowspan=2, padx=4, pady=4, sticky="ns")

            btn_load = customtkinter.CTkButton(
                btn_box,
                text="🔄",
                width=24,
                height=24,
                fg_color="transparent",
                hover_color=CARD_COLOR,
                text_color=PRIMARY_COLOR,
                font=customtkinter.CTkFont(size=12),
                command=lambda val=item: self.load_history_item(val),
            )
            btn_load.pack(side="left", padx=1)

            btn_del = customtkinter.CTkButton(
                btn_box,
                text="❌",
                width=24,
                height=24,
                fg_color="transparent",
                hover_color=CARD_COLOR,
                text_color=DANGER_COLOR,
                font=customtkinter.CTkFont(size=10),
                command=lambda val=index: self.delete_history_item(val),
            )
            btn_del.pack(side="left", padx=1)

    def load_history_item(self, item):
        """
        Loads selected history details back to the input/output controls.
        """
        self.input_textbox.delete("1.0", "end")
        self.input_textbox.insert("1.0", item["input"])
        self.shift_var.set(str(item["shift"]))
        self._update_output(item["output"])
        self.update_char_count()
        self.show_status("History trace loaded!", "success")

    def delete_history_item(self, index):
        """
        Removes a history card.
        """
        if 0 <= index < len(self.history):
            self.history.pop(index)
            self.update_history_ui()
            self.show_status("History item removed", "info")

    def clear_history(self):
        """
        Wipes out all history trace.
        """
        if not self.history:
            return
        self.history.clear()
        self.update_history_ui()
        self.show_status("History cleared", "info")

    def export_history(self):
        """
        Exports history logs to a local CSV file.
        """
        if not self.history:
            self.show_status("Error: No history to export", "danger")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            title="Export History Logs",
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(
                    ["Timestamp", "Operation", "Shift", "Input Text", "Output Text"]
                )
                for item in self.history:
                    writer.writerow(
                        [
                            item["timestamp"],
                            item["operation"],
                            item["shift"],
                            item["input"],
                            item["output"],
                        ]
                    )
            self.show_status("History logs exported successfully!", "success")
        except Exception as e:
            self.show_status(f"Export Error: {str(e)}", "danger")

    # ---------------- THEME & ABOUT DIALOGS ----------------

    def toggle_theme(self):
        """
        Toggles dark/light appearance.
        """
        if self.theme_var.get():
            customtkinter.set_appearance_mode("dark")
            self.show_status("Theme: Dark Mode enabled", "ready")
        else:
            customtkinter.set_appearance_mode("light")
            self.show_status("Theme: Light Mode enabled", "ready")

    def show_help(self):
        """
        Displays helper documentation dialog explaining Caesar Cipher workings.
        """
        message = (
            "--- HOW THE CAESAR CIPHER WORKS ---\n"
            "The Caesar Cipher is a classic substitution cipher where each letter in "
            "the plaintext message is shifted a fixed number of spaces down or up the alphabet.\n\n"
            "For example, with a Shift of 3:\n"
            "• 'A' is replaced by 'D'\n"
            "• 'B' is replaced by 'E'\n"
            "• 'Z' is replaced by 'C' (wrapping around)\n\n"
            "Digits, spaces, symbols, and punctuation remain entirely unchanged.\n\n"
            "--- APP SHORTCUTS ---\n"
            "• Ctrl + Enter: Trigger Encryption\n"
            "• Ctrl + Shift + Enter: Trigger Decryption\n"
            "• Ctrl + C: Copy cipher output to clipboard"
        )
        CustomDialog(self, "Cipher Help Guide", message, width=440, height=360)

    def show_about(self):
        """
        Displays about metadata information.
        """
        message = (
            "Caesar Cipher Encryptor\n"
            "Version 1.0.0\n\n"
            "A professional desktop utility constructed with Python and CustomTkinter, "
            "designed to showcase modular coding practices and clean layouts.\n\n"
            "Key Features Implemented:\n"
            "• Encrypt & Decrypt functions\n"
            "• Custom dark-slate theme and light configuration\n"
            "• History log tracking and CSV output export\n"
            "• Keyboard shortcut bindings\n"
            "• File loading and saving utilities\n\n"
            "License: MIT License\n"
            "Copyright © 2026. All rights reserved."
        )
        CustomDialog(self, "About Caesar Cipher App", message, width=440, height=380)


if __name__ == "__main__":
    app = CipherApp()
    app.mainloop()
