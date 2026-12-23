"""
main.py
-------
Student Mark Grading System - Main GUI Application
Built with Python 3, Tkinter, and SQLite for NIELIT O Level Python Programming.

How to run:
    python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

import database
from grading_utils import (
    SUBJECTS,
    MAX_MARKS_PER_SUBJECT,
    TOTAL_MAX_MARKS,
    GRADE_SCALE,
    calculate_result,
    format_number,
    validate_marks,
    validate_student_details,
)

# ---------------------------------------------------------------------------
# Color Palette (Professional Blue & White School Management Theme)
# ---------------------------------------------------------------------------
PRIMARY_NAVY = "#1E3A8A"       # Sidebar background & deep headings
PRIMARY_BLUE = "#2563EB"       # Main buttons & active highlights
PRIMARY_BLUE_HOVER = "#1D4ED8" # Button hover state
LIGHT_BLUE_BG = "#EFF6FF"      # Soft tinted panels & highlights
LIGHT_BLUE_BORDER = "#BFDBFE"  # Subtle blue border
PAGE_BG = "#F1F5F9"            # Main content background
CARD_BG = "#FFFFFF"            # White cards & panels
TEXT_DARK = "#1E293B"          # Main body text
TEXT_MUTED = "#64748B"         # Secondary / helper text
BORDER_GRAY = "#E2E8F0"        # Thin dividers & borders
SIDEBAR_HOVER = "#27479E"      # Sidebar button hover
SIDEBAR_TEXT = "#E2E8F0"       # Sidebar inactive text

SUCCESS_GREEN = "#15803D"      # Pass status text
SUCCESS_BG = "#DCFCE7"         # Pass badge background
DANGER_RED = "#B91C1C"         # Fail status / Delete button
DANGER_RED_HOVER = "#991B1B"
DANGER_BG = "#FEE2E2"          # Fail badge background
SECONDARY_BTN_BG = "#E2E8F0"   # Clear / neutral button
SECONDARY_BTN_HOVER = "#CBD5E1"

FONT_FAMILY = "Segoe UI"


class StudentGradingApp:
    """Main Tkinter application window for the Student Mark Grading System."""

    def __init__(self, root):
        self.root = root
        self.root.title("Student Mark Grading System")
        self.root.geometry("1120x680")
        self.root.minsize(980, 620)
        self.root.configure(bg=PAGE_BG)

        # Initialize the SQLite database table on startup
        database.init_db()

        # Keep references to pages, nav buttons, and currently displayed student
        self.pages = {}
        self.nav_buttons = {}
        self.active_page = None
        self.current_searched_student = None

        # Form input variables for Add Student page
        self.var_name = tk.StringVar()
        self.var_roll = tk.StringVar()
        self.var_class = tk.StringVar()
        self.subject_vars = {subject: tk.StringVar() for subject in SUBJECTS}

        # Live result preview variables on Add Student page
        self.preview_vars = {
            "total": tk.StringVar(value=f"-- / {TOTAL_MAX_MARKS}"),
            "percentage": tk.StringVar(value="-- %"),
            "grade": tk.StringVar(value="--"),
            "status": tk.StringVar(value="Pending"),
        }

        # Search input variable
        self.var_search_roll = tk.StringVar()

        # Dashboard stat StringVars
        self.stat_vars = {
            "total_students": tk.StringVar(value="0"),
            "average_marks": tk.StringVar(value="0 / 500"),
            "average_percentage": tk.StringVar(value="0.0%"),
            "passed_count": tk.StringVar(value="0"),
            "failed_count": tk.StringVar(value="0"),
        }

        # Configure ttk widget styles (Treeview table & scrollbars)
        self.configure_styles()

        # Build the overall layout: Sidebar + Header + Content Pages
        self.build_layout()

        # Build all 4 main pages
        self.build_dashboard_page()
        self.build_add_student_page()
        self.build_search_student_page()
        self.build_view_all_page()

        # Show Home Dashboard first
        self.show_page("dashboard")

    # -----------------------------------------------------------------------
    # Styling & Helper Widget Methods
    # -----------------------------------------------------------------------
    def configure_styles(self):
        """Apply clean blue-and-white styling to ttk widgets."""
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Student.Treeview",
            background=CARD_BG,
            foreground=TEXT_DARK,
            rowheight=32,
            fieldbackground=CARD_BG,
            borderwidth=0,
            font=(FONT_FAMILY, 9),
        )
        style.configure(
            "Student.Treeview.Heading",
            background=PRIMARY_NAVY,
            foreground=CARD_BG,
            font=(FONT_FAMILY, 9, "bold"),
            relief="flat",
            padding=(6, 8),
        )
        style.map(
            "Student.Treeview.Heading",
            background=[("active", PRIMARY_BLUE)],
        )
        style.map(
            "Student.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", PRIMARY_NAVY)],
        )

    def create_button(self, parent, text, command, bg=PRIMARY_BLUE, fg=CARD_BG,
                      hover_bg=PRIMARY_BLUE_HOVER, padx=16, pady=8, font_size=10):
        """Create a flat modern-looking button with hover color effect."""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=(FONT_FAMILY, font_size, "bold"),
            padx=padx,
            pady=pady,
        )
        btn.bind("<Enter>", lambda _event: btn.configure(bg=hover_bg))
        btn.bind("<Leave>", lambda _event: btn.configure(bg=bg))
        return btn

    def create_card(self, parent, padx=20, pady=18):
        """Create a white card container with a subtle border."""
        card = tk.Frame(
            parent,
            bg=CARD_BG,
            highlightbackground=BORDER_GRAY,
            highlightthickness=1,
            padx=padx,
            pady=pady,
        )
        return card

    # -----------------------------------------------------------------------
    # Main Window Layout (Sidebar + Top Header + Page Container)
    # -----------------------------------------------------------------------
    def build_layout(self):
        """Build the persistent sidebar, top header bar, and content area."""
        # Left Navigation Sidebar
        self.sidebar = tk.Frame(self.root, bg=PRIMARY_NAVY, width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # App Logo / Title in Sidebar
        brand_frame = tk.Frame(self.sidebar, bg=PRIMARY_NAVY, pady=24, padx=18)
        brand_frame.pack(fill="x")

        tk.Label(
            brand_frame,
            text="SMS",
            bg=PRIMARY_BLUE,
            fg=CARD_BG,
            font=(FONT_FAMILY, 13, "bold"),
            width=5,
            pady=6,
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(
            brand_frame,
            text="Student Mark\nGrading System",
            bg=PRIMARY_NAVY,
            fg=CARD_BG,
            justify="left",
            font=(FONT_FAMILY, 14, "bold"),
        ).pack(anchor="w")

        tk.Label(
            brand_frame,
            text="School Management App",
            bg=PRIMARY_NAVY,
            fg="#93C5FD",
            font=(FONT_FAMILY, 9),
        ).pack(anchor="w", pady=(4, 0))

        # Divider line
        tk.Frame(self.sidebar, bg="#2E4DA7", height=1).pack(fill="x", padx=18, pady=(0, 16))

        # Navigation items list
        nav_items = [
            ("dashboard", "Home Dashboard"),
            ("add", "Add Student"),
            ("search", "Search Student"),
            ("view_all", "View All Students"),
        ]

        for page_key, label in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=f"   {label}",
                command=lambda key=page_key: self.show_page(key),
                bg=PRIMARY_NAVY,
                fg=SIDEBAR_TEXT,
                activebackground=PRIMARY_BLUE,
                activeforeground=CARD_BG,
                relief="flat",
                bd=0,
                anchor="w",
                cursor="hand2",
                font=(FONT_FAMILY, 10, "bold"),
                padx=14,
                pady=12,
            )
            btn.pack(fill="x", padx=12, pady=3)
            btn.bind("<Enter>", lambda _e, k=page_key: self._on_nav_hover(k, True))
            btn.bind("<Leave>", lambda _e, k=page_key: self._on_nav_hover(k, False))
            self.nav_buttons[page_key] = btn

        # Footer note in Sidebar
        footer_frame = tk.Frame(self.sidebar, bg=PRIMARY_NAVY, padx=18, pady=18)
        footer_frame.pack(side="bottom", fill="x")
        tk.Frame(footer_frame, bg="#2E4DA7", height=1).pack(fill="x", pady=(0, 10))
        tk.Label(
            footer_frame,
            text="NIELIT O Level Project\nPython • Tkinter • SQLite",
            bg=PRIMARY_NAVY,
            fg="#93C5FD",
            justify="left",
            font=(FONT_FAMILY, 8),
        ).pack(anchor="w")

        # Right Main Area (Header + Content Container)
        right_area = tk.Frame(self.root, bg=PAGE_BG)
        right_area.pack(side="right", fill="both", expand=True)

        # Top White Header Bar
        header = tk.Frame(
            right_area,
            bg=CARD_BG,
            height=66,
            highlightbackground=BORDER_GRAY,
            highlightthickness=1,
            padx=26,
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        self.header_title_var = tk.StringVar(value="Home Dashboard")
        self.header_subtitle_var = tk.StringVar(value="Overview of student records and performance")

        title_box = tk.Frame(header, bg=CARD_BG)
        title_box.pack(side="left", pady=10)

        tk.Label(
            title_box,
            textvariable=self.header_title_var,
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 16, "bold"),
        ).pack(anchor="w")

        tk.Label(
            title_box,
            textvariable=self.header_subtitle_var,
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 9),
        ).pack(anchor="w")

        # Right badge on Header
        tk.Label(
            header,
            text="Student Mark Grading System",
            bg=LIGHT_BLUE_BG,
            fg=PRIMARY_BLUE,
            font=(FONT_FAMILY, 9, "bold"),
            padx=12,
            pady=6,
            highlightbackground=LIGHT_BLUE_BORDER,
            highlightthickness=1,
        ).pack(side="right", pady=16)

        # Container where individual pages are placed
        self.content_area = tk.Frame(right_area, bg=PAGE_BG, padx=24, pady=20)
        self.content_area.pack(fill="both", expand=True)

    def _on_nav_hover(self, page_key, entering):
        """Highlight sidebar button on hover unless it is already active."""
        if page_key == self.active_page:
            return
        color = SIDEBAR_HOVER if entering else PRIMARY_NAVY
        self.nav_buttons[page_key].configure(bg=color)

    def show_page(self, page_key):
        """Switch the visible page and update header text & sidebar highlight."""
        headers = {
            "dashboard": (
                "Home Dashboard",
                "Summary of total students, average marks, and grading rules",
            ),
            "add": (
                "Add Student Details",
                "Enter student information and marks across 5 subjects",
            ),
            "search": (
                "Search Student",
                "Look up a student's complete result card using their Roll Number",
            ),
            "view_all": (
                "View All Students",
                "Browse, inspect, or delete saved student records",
            ),
        }

        self.active_page = page_key

        # Update sidebar button colors
        for key, btn in self.nav_buttons.items():
            if key == page_key:
                btn.configure(bg=PRIMARY_BLUE, fg=CARD_BG)
            else:
                btn.configure(bg=PRIMARY_NAVY, fg=SIDEBAR_TEXT)

        # Update header text
        title, subtitle = headers[page_key]
        self.header_title_var.set(title)
        self.header_subtitle_var.set(subtitle)

        # Hide all pages, then show the selected one
        for frame in self.pages.values():
            frame.pack_forget()
        self.pages[page_key].pack(fill="both", expand=True)

        # Refresh data whenever entering dashboard or view_all pages
        if page_key == "dashboard":
            self.refresh_dashboard()
        elif page_key == "view_all":
            self.refresh_students_table()

    # -----------------------------------------------------------------------
    # Page 1: Home Dashboard
    # -----------------------------------------------------------------------
    def build_dashboard_page(self):
        """Create the Home Dashboard with KPI stat cards, quick actions & grade scale."""
        page = tk.Frame(self.content_area, bg=PAGE_BG)
        self.pages["dashboard"] = page

        # Welcome Banner
        banner = tk.Frame(page, bg=PRIMARY_BLUE, padx=24, pady=18)
        banner.pack(fill="x", pady=(0, 18))

        banner_text = tk.Frame(banner, bg=PRIMARY_BLUE)
        banner_text.pack(side="left", fill="x", expand=True)

        tk.Label(
            banner_text,
            text="Welcome to Student Mark Grading System",
            bg=PRIMARY_BLUE,
            fg=CARD_BG,
            font=(FONT_FAMILY, 15, "bold"),
        ).pack(anchor="w")

        tk.Label(
            banner_text,
            text="Manage student marks, calculate totals and percentages automatically, assign grades, and generate instant result cards.",
            bg=PRIMARY_BLUE,
            fg="#DBEAFE",
            font=(FONT_FAMILY, 9),
        ).pack(anchor="w", pady=(4, 0))

        self.create_button(
            banner,
            text="+ Add New Student",
            command=lambda: self.show_page("add"),
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            hover_bg="#DBEAFE",
            padx=18,
            pady=9,
        ).pack(side="right", padx=(16, 0))

        # Summary Statistics Cards Row
        stats_row = tk.Frame(page, bg=PAGE_BG)
        stats_row.pack(fill="x", pady=(0, 18))

        stat_configs = [
            ("Total Students", self.stat_vars["total_students"], "Saved in database", PRIMARY_BLUE),
            ("Average Marks", self.stat_vars["average_marks"], f"Out of {TOTAL_MAX_MARKS} marks", PRIMARY_NAVY),
            ("Average Percentage", self.stat_vars["average_percentage"], "Overall class average", "#0284C7"),
            ("Passed / Failed", None, "Based on 33% passing rule", SUCCESS_GREEN),
        ]

        for col_index, (title, var, caption, accent_color) in enumerate(stat_configs):
            stats_row.columnconfigure(col_index, weight=1)
            card = self.create_card(stats_row, padx=18, pady=14)
            padx_left = 0 if col_index == 0 else 8
            padx_right = 0 if col_index == 3 else 8
            card.grid(row=0, column=col_index, sticky="nsew", padx=(padx_left, padx_right))

            # Blue/Green colored top accent bar inside the card
            tk.Frame(card, bg=accent_color, height=4).pack(fill="x", pady=(0, 10))

            tk.Label(
                card,
                text=title,
                bg=CARD_BG,
                fg=TEXT_MUTED,
                font=(FONT_FAMILY, 9, "bold"),
            ).pack(anchor="w")

            if var is not None:
                tk.Label(
                    card,
                    textvariable=var,
                    bg=CARD_BG,
                    fg=TEXT_DARK,
                    font=(FONT_FAMILY, 20, "bold"),
                ).pack(anchor="w", pady=(4, 2))
            else:
                pf_row = tk.Frame(card, bg=CARD_BG)
                pf_row.pack(anchor="w", pady=(4, 2))
                tk.Label(
                    pf_row,
                    textvariable=self.stat_vars["passed_count"],
                    bg=CARD_BG,
                    fg=SUCCESS_GREEN,
                    font=(FONT_FAMILY, 20, "bold"),
                ).pack(side="left")
                tk.Label(
                    pf_row,
                    text="  /  ",
                    bg=CARD_BG,
                    fg=TEXT_MUTED,
                    font=(FONT_FAMILY, 16, "bold"),
                ).pack(side="left")
                tk.Label(
                    pf_row,
                    textvariable=self.stat_vars["failed_count"],
                    bg=CARD_BG,
                    fg=DANGER_RED,
                    font=(FONT_FAMILY, 20, "bold"),
                ).pack(side="left")

            tk.Label(
                card,
                text=caption,
                bg=CARD_BG,
                fg=TEXT_MUTED,
                font=(FONT_FAMILY, 8),
            ).pack(anchor="w")

        # Bottom Two-Column Section: Quick Actions (left) & Grade Scale Reference (right)
        bottom_row = tk.Frame(page, bg=PAGE_BG)
        bottom_row.pack(fill="both", expand=True)
        bottom_row.columnconfigure(0, weight=1)
        bottom_row.columnconfigure(1, weight=1)

        # Left Card: Quick Actions + Subjects List
        actions_card = self.create_card(bottom_row, padx=22, pady=18)
        actions_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(
            actions_card,
            text="Quick Actions",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 12, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        self.create_button(
            actions_card,
            text="Add Student Details",
            command=lambda: self.show_page("add"),
            pady=10,
        ).pack(fill="x", pady=4)

        self.create_button(
            actions_card,
            text="Search Student by Roll Number",
            command=lambda: self.show_page("search"),
            bg=LIGHT_BLUE_BG,
            fg=PRIMARY_NAVY,
            hover_bg="#DBEAFE",
            pady=10,
        ).pack(fill="x", pady=4)

        self.create_button(
            actions_card,
            text="View All Student Records",
            command=lambda: self.show_page("view_all"),
            bg=LIGHT_BLUE_BG,
            fg=PRIMARY_NAVY,
            hover_bg="#DBEAFE",
            pady=10,
        ).pack(fill="x", pady=4)

        tk.Frame(actions_card, bg=BORDER_GRAY, height=1).pack(fill="x", pady=16)

        tk.Label(
            actions_card,
            text="Subjects Evaluated (100 Marks Each)",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 10, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        subjects_text = "  •  ".join(SUBJECTS)
        tk.Label(
            actions_card,
            text=subjects_text,
            bg=LIGHT_BLUE_BG,
            fg=TEXT_DARK,
            font=(FONT_FAMILY, 9),
            padx=12,
            pady=10,
            wraplength=360,
            justify="left",
        ).pack(fill="x")

        # Right Card: Grading Scale Table
        scale_card = self.create_card(bottom_row, padx=22, pady=18)
        scale_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(
            scale_card,
            text="Grading Scale Reference",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 12, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        # Table header
        hdr = tk.Frame(scale_card, bg=PRIMARY_NAVY, padx=10, pady=7)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Percentage", bg=PRIMARY_NAVY, fg=CARD_BG,
                 font=(FONT_FAMILY, 9, "bold"), width=15, anchor="w").pack(side="left")
        tk.Label(hdr, text="Grade", bg=PRIMARY_NAVY, fg=CARD_BG,
                 font=(FONT_FAMILY, 9, "bold"), width=8, anchor="center").pack(side="left")
        tk.Label(hdr, text="Remark", bg=PRIMARY_NAVY, fg=CARD_BG,
                 font=(FONT_FAMILY, 9, "bold"), anchor="w").pack(side="left", padx=(8, 0))

        # Table rows populated using a loop over GRADE_SCALE
        for index, item in enumerate(GRADE_SCALE):
            row_bg = CARD_BG if index % 2 == 0 else LIGHT_BLUE_BG
            row = tk.Frame(scale_card, bg=row_bg, padx=10, pady=6)
            row.pack(fill="x")

            grade_color = DANGER_RED if item["grade"] == "Fail" else PRIMARY_NAVY
            tk.Label(row, text=item["range"], bg=row_bg, fg=TEXT_DARK,
                     font=(FONT_FAMILY, 9), width=15, anchor="w").pack(side="left")
            tk.Label(row, text=item["grade"], bg=row_bg, fg=grade_color,
                     font=(FONT_FAMILY, 9, "bold"), width=8, anchor="center").pack(side="left")
            tk.Label(row, text=item["remark"], bg=row_bg, fg=TEXT_MUTED,
                     font=(FONT_FAMILY, 9), anchor="w").pack(side="left", padx=(8, 0))

    def refresh_dashboard(self):
        """Fetch latest statistics from SQLite and update the dashboard cards."""
        stats = database.get_dashboard_stats()
        self.stat_vars["total_students"].set(str(stats["total_students"]))
        self.stat_vars["average_marks"].set(
            f"{format_number(stats['average_marks'])} / {TOTAL_MAX_MARKS}"
        )
        self.stat_vars["average_percentage"].set(f"{stats['average_percentage']:.2f}%")
        self.stat_vars["passed_count"].set(str(stats["passed_count"]))
        self.stat_vars["failed_count"].set(str(stats["failed_count"]))

    # -----------------------------------------------------------------------
    # Page 2: Add Student Details & Live Result Calculator
    # -----------------------------------------------------------------------
    def build_add_student_page(self):
        """Create the Add Student form and live result preview panel."""
        page = tk.Frame(self.content_area, bg=PAGE_BG)
        self.pages["add"] = page

        # Split into 2 columns: Left = Form, Right = Live Calculation Preview
        page.columnconfigure(0, weight=3)
        page.columnconfigure(1, weight=2)

        # Left Card: Student Details & Subject Marks Form
        form_card = self.create_card(page, padx=24, pady=20)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            form_card,
            text="Student Information",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 12, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        info_fields = [
            ("Student Name", self.var_name),
            ("Roll Number", self.var_roll),
            ("Class", self.var_class),
        ]

        row_idx = 1
        for label_text, var in info_fields:
            tk.Label(
                form_card,
                text=f"{label_text}:",
                bg=CARD_BG,
                fg=TEXT_DARK,
                font=(FONT_FAMILY, 10, "bold"),
            ).grid(row=row_idx, column=0, sticky="w", pady=6, padx=(0, 14))

            entry = tk.Entry(
                form_card,
                textvariable=var,
                font=(FONT_FAMILY, 10),
                bg="#F8FAFC",
                fg=TEXT_DARK,
                relief="solid",
                bd=1,
                width=28,
            )
            entry.grid(row=row_idx, column=1, sticky="ew", pady=6, ipady=4)
            row_idx += 1

        form_card.columnconfigure(1, weight=1)

        # Divider
        tk.Frame(form_card, bg=BORDER_GRAY, height=1).grid(
            row=row_idx, column=0, columnspan=2, sticky="ew", pady=14
        )
        row_idx += 1

        tk.Label(
            form_card,
            text=f"Subject Marks (0 to {MAX_MARKS_PER_SUBJECT})",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 12, "bold"),
        ).grid(row=row_idx, column=0, columnspan=2, sticky="w", pady=(0, 10))
        row_idx += 1

        # Create Entry inputs for all 5 subjects using a loop
        for subject in SUBJECTS:
            tk.Label(
                form_card,
                text=f"{subject}:",
                bg=CARD_BG,
                fg=TEXT_DARK,
                font=(FONT_FAMILY, 10),
            ).grid(row=row_idx, column=0, sticky="w", pady=5, padx=(0, 14))

            entry = tk.Entry(
                form_card,
                textvariable=self.subject_vars[subject],
                font=(FONT_FAMILY, 10),
                bg="#F8FAFC",
                fg=TEXT_DARK,
                relief="solid",
                bd=1,
            )
            entry.grid(row=row_idx, column=1, sticky="ew", pady=5, ipady=4)
            row_idx += 1

        # Form Action Buttons
        btn_row = tk.Frame(form_card, bg=CARD_BG)
        btn_row.grid(row=row_idx, column=0, columnspan=2, sticky="ew", pady=(18, 0))

        self.create_button(
            btn_row,
            text="Save Student Record",
            command=self.handle_add_student,
            bg=PRIMARY_BLUE,
            hover_bg=PRIMARY_BLUE_HOVER,
            padx=16,
            pady=9,
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            btn_row,
            text="Calculate Result",
            command=self.handle_preview_calculation,
            bg=PRIMARY_NAVY,
            hover_bg=SIDEBAR_HOVER,
            padx=14,
            pady=9,
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            btn_row,
            text="Clear Form",
            command=self.clear_add_form,
            bg=SECONDARY_BTN_BG,
            fg=TEXT_DARK,
            hover_bg=SECONDARY_BTN_HOVER,
            padx=14,
            pady=9,
        ).pack(side="left")

        # Right Card: Live Result Summary Preview
        preview_card = self.create_card(page, padx=24, pady=20)
        preview_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(
            preview_card,
            text="Calculated Result Preview",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 12, "bold"),
        ).pack(anchor="w")

        tk.Label(
            preview_card,
            text="Click 'Calculate Result' to preview marks before saving.",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 9),
            wraplength=290,
            justify="left",
        ).pack(anchor="w", pady=(4, 16))

        preview_items = [
            ("Total Marks", self.preview_vars["total"]),
            ("Percentage", self.preview_vars["percentage"]),
            ("Assigned Grade", self.preview_vars["grade"]),
        ]

        for label_text, var in preview_items:
            box = tk.Frame(
                preview_card,
                bg=LIGHT_BLUE_BG,
                highlightbackground=LIGHT_BLUE_BORDER,
                highlightthickness=1,
                padx=14,
                pady=10,
            )
            box.pack(fill="x", pady=6)
            tk.Label(
                box,
                text=label_text,
                bg=LIGHT_BLUE_BG,
                fg=TEXT_MUTED,
                font=(FONT_FAMILY, 9, "bold"),
            ).pack(anchor="w")
            tk.Label(
                box,
                textvariable=var,
                bg=LIGHT_BLUE_BG,
                fg=PRIMARY_NAVY,
                font=(FONT_FAMILY, 16, "bold"),
            ).pack(anchor="w", pady=(2, 0))

        # Status Badge
        self.preview_status_label = tk.Label(
            preview_card,
            textvariable=self.preview_vars["status"],
            bg=SECONDARY_BTN_BG,
            fg=TEXT_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            pady=10,
        )
        self.preview_status_label.pack(fill="x", pady=(14, 12))

        # Helpful note
        tk.Label(
            preview_card,
            text="Validation Checks:\n• No empty fields allowed\n• Marks must be between 0 and 100\n• Duplicate Roll Numbers are blocked",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 9),
            justify="left",
        ).pack(anchor="w", pady=(6, 0))

    def _collect_raw_marks(self):
        """Read raw text values from all 5 subject Entry widgets into a dictionary."""
        raw_marks = {}
        for subject in SUBJECTS:
            raw_marks[subject] = self.subject_vars[subject].get()
        return raw_marks

    def _update_preview_panel(self, result):
        """Display calculated total, percentage, grade, and status on the preview card."""
        self.preview_vars["total"].set(f"{format_number(result['total'])} / {TOTAL_MAX_MARKS}")
        self.preview_vars["percentage"].set(f"{result['percentage']:.2f} %")
        self.preview_vars["grade"].set(result["grade"])
        self.preview_vars["status"].set(f"Status: {result['status'].upper()}")

        if result["status"] == "Pass":
            self.preview_status_label.configure(bg=SUCCESS_BG, fg=SUCCESS_GREEN)
        else:
            self.preview_status_label.configure(bg=DANGER_BG, fg=DANGER_RED)

    def handle_preview_calculation(self):
        """Validate entered marks and show the calculated result preview."""
        is_valid, error_msg, parsed_marks = validate_marks(self._collect_raw_marks())
        if not is_valid:
            messagebox.showerror("Invalid Marks", error_msg)
            return

        result = calculate_result(parsed_marks)
        self._update_preview_panel(result)

    def handle_add_student(self):
        """Validate form inputs, calculate result, and save student record to SQLite."""
        # Step 1: Validate basic student details
        details_ok, details_err, clean_details = validate_student_details(
            self.var_name.get(),
            self.var_roll.get(),
            self.var_class.get(),
        )
        if not details_ok:
            messagebox.showerror("Validation Error", details_err)
            return

        # Step 2: Validate marks for all 5 subjects
        marks_ok, marks_err, parsed_marks = validate_marks(self._collect_raw_marks())
        if not marks_ok:
            messagebox.showerror("Validation Error", marks_err)
            return

        # Step 3: Prevent duplicate roll numbers before inserting
        existing = database.get_student_by_roll(clean_details["roll_no"])
        if existing is not None:
            messagebox.showwarning(
                "Duplicate Roll Number",
                f"Roll Number '{clean_details['roll_no']}' is already registered to {existing['name']}.",
            )
            return

        # Step 4: Automatically calculate total, percentage, grade, and status
        result = calculate_result(parsed_marks)
        self._update_preview_panel(result)

        # Step 5: Build student record dictionary and save to SQLite
        record = {
            "roll_no": clean_details["roll_no"],
            "name": clean_details["name"],
            "student_class": clean_details["student_class"],
            "english": parsed_marks["English"],
            "mathematics": parsed_marks["Mathematics"],
            "science": parsed_marks["Science"],
            "computer": parsed_marks["Computer"],
            "hindi": parsed_marks["Hindi"],
            "total": result["total"],
            "percentage": result["percentage"],
            "grade": result["grade"],
            "status": result["status"],
        }

        saved, message = database.add_student(record)
        if not saved:
            messagebox.showerror("Save Error", message)
            return

        # Refresh dashboard stats and show formatted result card popup
        self.refresh_dashboard()
        messagebox.showinfo("Success", message)
        self.open_result_popup(record)
        self.clear_add_form()

    def clear_add_form(self):
        """Clear all input boxes and reset the preview card."""
        self.var_name.set("")
        self.var_roll.set("")
        self.var_class.set("")
        for subject in SUBJECTS:
            self.subject_vars[subject].set("")

        self.preview_vars["total"].set(f"-- / {TOTAL_MAX_MARKS}")
        self.preview_vars["percentage"].set("-- %")
        self.preview_vars["grade"].set("--")
        self.preview_vars["status"].set("Pending")
        self.preview_status_label.configure(bg=SECONDARY_BTN_BG, fg=TEXT_DARK)

    # -----------------------------------------------------------------------
    # Page 3: Search Student & Full Result Display
    # -----------------------------------------------------------------------
    def build_search_student_page(self):
        """Create the Search Student page with Roll Number input and result card."""
        page = tk.Frame(self.content_area, bg=PAGE_BG)
        self.pages["search"] = page

        # Top Search Bar Card
        search_card = self.create_card(page, padx=22, pady=16)
        search_card.pack(fill="x", pady=(0, 16))

        tk.Label(
            search_card,
            text="Enter Roll Number:",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 10, "bold"),
        ).pack(side="left", padx=(0, 12))

        search_entry = tk.Entry(
            search_card,
            textvariable=self.var_search_roll,
            font=(FONT_FAMILY, 11),
            bg="#F8FAFC",
            fg=TEXT_DARK,
            relief="solid",
            bd=1,
            width=26,
        )
        search_entry.pack(side="left", ipady=5, padx=(0, 12))
        search_entry.bind("<Return>", lambda _event: self.handle_search_student())

        self.create_button(
            search_card,
            text="Search",
            command=self.handle_search_student,
            padx=20,
            pady=8,
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            search_card,
            text="Clear",
            command=self.clear_search_result,
            bg=SECONDARY_BTN_BG,
            fg=TEXT_DARK,
            hover_bg=SECONDARY_BTN_HOVER,
            padx=16,
            pady=8,
        ).pack(side="left")

        # Result Display Container (populated when a student is found)
        self.search_result_container = tk.Frame(page, bg=PAGE_BG)
        self.search_result_container.pack(fill="both", expand=True)
        self._show_search_placeholder("Enter a Roll Number above and click 'Search' to view the student's result card.")

    def _show_search_placeholder(self, message):
        """Show a clean informational placeholder inside the search result area."""
        for widget in self.search_result_container.winfo_children():
            widget.destroy()

        card = self.create_card(self.search_result_container, padx=30, pady=48)
        card.pack(fill="both", expand=True)

        tk.Label(
            card,
            text="Student Result Card",
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 14, "bold"),
        ).pack(pady=(0, 8))

        tk.Label(
            card,
            text=message,
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 10),
        ).pack()

    def handle_search_student(self):
        """Search the database by roll number and display the full result card."""
        roll_no = self.var_search_roll.get().strip()
        if not roll_no:
            messagebox.showerror("Input Required", "Please enter a Roll Number to search.")
            return

        student = database.get_student_by_roll(roll_no)
        if student is None:
            self.current_searched_student = None
            self._show_search_placeholder(f"No student record found for Roll Number '{roll_no}'.")
            messagebox.showinfo("Not Found", f"No student found with Roll Number '{roll_no}'.")
            return

        self.current_searched_student = student

        for widget in self.search_result_container.winfo_children():
            widget.destroy()

        self.render_result_card(self.search_result_container, student, show_delete=True)

    def clear_search_result(self):
        """Reset the search box and result card area."""
        self.var_search_roll.set("")
        self.current_searched_student = None
        self._show_search_placeholder("Enter a Roll Number above and click 'Search' to view the student's result card.")

    def render_result_card(self, parent, student, show_delete=False):
        """Render a neat, formatted student result card inside any container."""
        card = self.create_card(parent, padx=26, pady=20)
        card.pack(fill="both", expand=True)

        # Header row: Student name, Roll No, Class & Pass/Fail badge
        top_row = tk.Frame(card, bg=CARD_BG)
        top_row.pack(fill="x", pady=(0, 14))

        info_col = tk.Frame(top_row, bg=CARD_BG)
        info_col.pack(side="left")

        tk.Label(
            info_col,
            text=student["name"],
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 16, "bold"),
        ).pack(anchor="w")

        tk.Label(
            info_col,
            text=f"Roll Number: {student['roll_no']}    |    Class: {student['student_class']}",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 10),
        ).pack(anchor="w", pady=(2, 0))

        is_pass = student["status"] == "Pass"
        badge_bg = SUCCESS_BG if is_pass else DANGER_BG
        badge_fg = SUCCESS_GREEN if is_pass else DANGER_RED

        tk.Label(
            top_row,
            text=f"RESULT: {student['status'].upper()}",
            bg=badge_bg,
            fg=badge_fg,
            font=(FONT_FAMILY, 11, "bold"),
            padx=16,
            pady=8,
        ).pack(side="right")

        # Subject Marks Breakdown Table
        table_header = tk.Frame(card, bg=PRIMARY_NAVY, padx=14, pady=8)
        table_header.pack(fill="x")
        tk.Label(table_header, text="Subject", bg=PRIMARY_NAVY, fg=CARD_BG,
                 font=(FONT_FAMILY, 10, "bold"), width=18, anchor="w").pack(side="left")
        tk.Label(table_header, text="Max Marks", bg=PRIMARY_NAVY, fg=CARD_BG,
                 font=(FONT_FAMILY, 10, "bold"), width=12, anchor="center").pack(side="left")
        tk.Label(table_header, text="Marks Obtained", bg=PRIMARY_NAVY, fg=CARD_BG,
                 font=(FONT_FAMILY, 10, "bold"), width=16, anchor="center").pack(side="left")

        subject_keys = [
            ("English", "english"),
            ("Mathematics", "mathematics"),
            ("Science", "science"),
            ("Computer", "computer"),
            ("Hindi", "hindi"),
        ]

        for idx, (label, key) in enumerate(subject_keys):
            row_bg = CARD_BG if idx % 2 == 0 else LIGHT_BLUE_BG
            row = tk.Frame(card, bg=row_bg, padx=14, pady=7)
            row.pack(fill="x")

            tk.Label(row, text=label, bg=row_bg, fg=TEXT_DARK,
                     font=(FONT_FAMILY, 10), width=18, anchor="w").pack(side="left")
            tk.Label(row, text=str(MAX_MARKS_PER_SUBJECT), bg=row_bg, fg=TEXT_MUTED,
                     font=(FONT_FAMILY, 10), width=12, anchor="center").pack(side="left")
            tk.Label(row, text=format_number(student[key]), bg=row_bg, fg=PRIMARY_NAVY,
                     font=(FONT_FAMILY, 10, "bold"), width=16, anchor="center").pack(side="left")

        # Summary Metrics Row: Total, Percentage, Grade, Status
        summary_row = tk.Frame(card, bg=CARD_BG)
        summary_row.pack(fill="x", pady=(18, 0))

        summary_items = [
            ("Total Marks", f"{format_number(student['total'])} / {TOTAL_MAX_MARKS}", PRIMARY_NAVY),
            ("Percentage", f"{student['percentage']:.2f}%", PRIMARY_BLUE),
            ("Grade", student["grade"], DANGER_RED if student["grade"] == "Fail" else PRIMARY_NAVY),
            ("Status", student["status"], badge_fg),
        ]

        for idx, (label, value, color) in enumerate(summary_items):
            summary_row.columnconfigure(idx, weight=1)
            box = tk.Frame(
                summary_row,
                bg=LIGHT_BLUE_BG,
                highlightbackground=LIGHT_BLUE_BORDER,
                highlightthickness=1,
                padx=12,
                pady=10,
            )
            box.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 5, 0 if idx == 3 else 5))

            tk.Label(box, text=label, bg=LIGHT_BLUE_BG, fg=TEXT_MUTED,
                     font=(FONT_FAMILY, 9, "bold")).pack(anchor="w")
            tk.Label(box, text=value, bg=LIGHT_BLUE_BG, fg=color,
                     font=(FONT_FAMILY, 14, "bold")).pack(anchor="w", pady=(2, 0))

        if show_delete:
            action_bar = tk.Frame(card, bg=CARD_BG)
            action_bar.pack(fill="x", pady=(18, 0))
            self.create_button(
                action_bar,
                text="Delete This Student",
                command=lambda r=student["roll_no"], n=student["name"]: self._delete_from_search(r, n),
                bg=DANGER_RED,
                hover_bg=DANGER_RED_HOVER,
                padx=16,
                pady=8,
            ).pack(side="right")

    def _delete_from_search(self, roll_no, name):
        """Delete the currently displayed student after confirmation."""
        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete the record for:\n\nName: {name}\nRoll Number: {roll_no}?",
        )
        if not confirmed:
            return

        deleted, msg = database.delete_student(roll_no)
        if deleted:
            messagebox.showinfo("Deleted", msg)
            self.clear_search_result()
            self.refresh_dashboard()
        else:
            messagebox.showerror("Error", msg)

    def open_result_popup(self, student):
        """Open a clean popup window displaying the student's complete result card."""
        popup = tk.Toplevel(self.root)
        popup.title(f"Result Card - {student['name']} ({student['roll_no']})")
        popup.geometry("640x555")
        popup.resizable(False, False)
        popup.configure(bg=PAGE_BG)
        popup.transient(self.root)
        popup.grab_set()

        wrapper = tk.Frame(popup, bg=PAGE_BG, padx=18, pady=18)
        wrapper.pack(fill="both", expand=True)

        self.render_result_card(wrapper, student, show_delete=False)

        self.create_button(
            wrapper,
            text="Close",
            command=popup.destroy,
            bg=PRIMARY_NAVY,
            hover_bg=SIDEBAR_HOVER,
            padx=22,
            pady=7,
        ).pack(pady=(12, 0))

    # -----------------------------------------------------------------------
    # Page 4: View All Students Table & Delete Student
    # -----------------------------------------------------------------------
    def build_view_all_page(self):
        """Create the View All Students page with a sortable-style table and actions."""
        page = tk.Frame(self.content_area, bg=PAGE_BG)
        self.pages["view_all"] = page

        card = self.create_card(page, padx=18, pady=16)
        card.pack(fill="both", expand=True)

        # Toolbar row above the table
        toolbar = tk.Frame(card, bg=CARD_BG)
        toolbar.pack(fill="x", pady=(0, 12))

        self.table_count_var = tk.StringVar(value="Total Records: 0")
        tk.Label(
            toolbar,
            textvariable=self.table_count_var,
            bg=CARD_BG,
            fg=PRIMARY_NAVY,
            font=(FONT_FAMILY, 11, "bold"),
        ).pack(side="left")

        self.create_button(
            toolbar,
            text="Delete Selected",
            command=self.handle_delete_selected,
            bg=DANGER_RED,
            hover_bg=DANGER_RED_HOVER,
            padx=14,
            pady=6,
            font_size=9,
        ).pack(side="right", padx=(6, 0))

        self.create_button(
            toolbar,
            text="View Result Card",
            command=self.handle_view_selected_result,
            bg=PRIMARY_BLUE,
            hover_bg=PRIMARY_BLUE_HOVER,
            padx=14,
            pady=6,
            font_size=9,
        ).pack(side="right", padx=(6, 0))

        self.create_button(
            toolbar,
            text="Refresh Table",
            command=self.refresh_students_table,
            bg=SECONDARY_BTN_BG,
            fg=TEXT_DARK,
            hover_bg=SECONDARY_BTN_HOVER,
            padx=14,
            pady=6,
            font_size=9,
        ).pack(side="right")

        # Table Frame with Vertical and Horizontal Scrollbars
        table_frame = tk.Frame(card, bg=CARD_BG)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "roll_no", "name", "student_class",
            "english", "mathematics", "science", "computer", "hindi",
            "total", "percentage", "grade", "status",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Student.Treeview",
            selectmode="browse",
        )

        headings = {
            "roll_no": ("Roll No", 74),
            "name": ("Student Name", 134),
            "student_class": ("Class", 64),
            "english": ("English", 56),
            "mathematics": ("Maths", 56),
            "science": ("Science", 56),
            "computer": ("Computer", 64),
            "hindi": ("Hindi", 52),
            "total": ("Total", 58),
            "percentage": ("Percent", 66),
            "grade": ("Grade", 52),
            "status": ("Status", 58),
        }

        for col, (title, width) in headings.items():
            anchor = "w" if col == "name" else "center"
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, minwidth=54, anchor=anchor)

        # Row colors for readability
        self.tree.tag_configure("even", background=CARD_BG)
        self.tree.tag_configure("odd", background=LIGHT_BLUE_BG)
        self.tree.tag_configure("fail_row", foreground=DANGER_RED)

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Double-click on a row opens that student's result card
        self.tree.bind("<Double-1>", lambda _event: self.handle_view_selected_result())

        # Empty-state helper label below table
        self.empty_hint_var = tk.StringVar(value="")
        tk.Label(
            card,
            textvariable=self.empty_hint_var,
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 9),
        ).pack(anchor="w", pady=(8, 0))

    def refresh_students_table(self):
        """Reload all saved student records from SQLite into the table."""
        # Clear existing rows
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        students = database.get_all_students()
        self.table_count_var.set(f"Total Records: {len(students)}")

        if not students:
            self.empty_hint_var.set(
                "No student records found yet. Go to 'Add Student' to add your first student."
            )
            return

        self.empty_hint_var.set("Tip: Double-click any row to open the full Result Card.")

        for index, s in enumerate(students):
            tags = ["even" if index % 2 == 0 else "odd"]
            if s["status"] == "Fail":
                tags.append("fail_row")

            self.tree.insert(
                "",
                "end",
                values=(
                    s["roll_no"],
                    s["name"],
                    s["student_class"],
                    format_number(s["english"]),
                    format_number(s["mathematics"]),
                    format_number(s["science"]),
                    format_number(s["computer"]),
                    format_number(s["hindi"]),
                    format_number(s["total"]),
                    f"{s['percentage']:.2f}%",
                    s["grade"],
                    s["status"],
                ),
                tags=tuple(tags),
            )

    def _get_selected_roll_and_name(self):
        """Return (roll_no, name) for the currently selected table row, or (None, None)."""
        selected = self.tree.selection()
        if not selected:
            return None, None
        values = self.tree.item(selected[0], "values")
        return str(values[0]), str(values[1])

    def handle_view_selected_result(self):
        """Open the result card popup for the selected student in the table."""
        roll_no, _name = self._get_selected_roll_and_name()
        if roll_no is None:
            messagebox.showwarning("No Selection", "Please select a student from the table first.")
            return

        student = database.get_student_by_roll(roll_no)
        if student is None:
            messagebox.showerror("Not Found", f"Record for Roll Number '{roll_no}' could not be found.")
            self.refresh_students_table()
            return

        self.open_result_popup(student)

    def handle_delete_selected(self):
        """Delete the selected student record after confirmation."""
        roll_no, name = self._get_selected_roll_and_name()
        if roll_no is None:
            messagebox.showwarning("No Selection", "Please select a student row to delete.")
            return

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete this student record?\n\nName: {name}\nRoll Number: {roll_no}",
        )
        if not confirmed:
            return

        deleted, message = database.delete_student(roll_no)
        if deleted:
            messagebox.showinfo("Deleted", message)
            self.refresh_students_table()
            self.refresh_dashboard()
        else:
            messagebox.showerror("Error", message)


def main():
    """Start the Tkinter Student Mark Grading System application."""
    root = tk.Tk()
    StudentGradingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
