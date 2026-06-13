import os
import sys
import time
import threading
import math
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import scrolledtext

import psutil

# SynaptiMesh modules
import logger_framework
import router
import desktop_module
import media_module
import navigation_module
import ai_assistant
import stabilization_tests
import bci_signal_processor
import json

# Color Palette Configuration
BG_MAIN = "#0F172A"       # Deep slate main background
BG_CARD = "#1E293B"       # Dark blue-gray card background
COLOR_PRIMARY = "#3B82F6" # Electric Blue highlight
COLOR_SUCCESS = "#10B981" # Emerald Green
COLOR_WARNING = "#F59E0B" # Amber
COLOR_ERROR = "#EF4444"   # Red
COLOR_TEXT = "#F8FAFC"    # Crisp light text
COLOR_MUTED = "#94A3B8"   # Slate gray text

class SynaptiMeshDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("SynaptiMesh Control Integration & Diagnostic Suite")
        self.geometry("1280x820")
        self.configure(bg=BG_MAIN)
        self.resizable(True, True)
        
        # Apply TTK Theme Styles
        self.setup_ttk_styles()
        
        # Performance/Logging counters
        self.uptime_start = time.time()
        self.processed_count = 0
        self.success_count = 0
        self.failed_count = 0
        
        # App Configuration
        self.simulation_mode = tk.BooleanVar(value=True)
        
        # Set up GUI layouts
        self.create_layout()
        
        # Start uptime timer and canvas animations
        self.update_uptime_tick()
        self.animate_eeg_tick()
        
        # Pre-load calibration settings into sliders
        self.load_calibration_to_gui()
        
    def setup_ttk_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Combobox styling
        style.configure("TCombobox", 
                        fieldbackground=BG_CARD, 
                        background=COLOR_PRIMARY, 
                        foreground=COLOR_TEXT, 
                        bordercolor=BG_CARD, 
                        arrowcolor=COLOR_TEXT)
        style.map("TCombobox", 
                  fieldbackground=[("readonly", BG_CARD)],
                  foreground=[("readonly", COLOR_TEXT)])
                  
        # Treeview (Analytics Table) styling
        style.configure("Treeview", 
                        background=BG_CARD, 
                        foreground=COLOR_TEXT, 
                        fieldbackground=BG_CARD, 
                        rowheight=28, 
                        borderwidth=0)
        style.configure("Treeview.Heading", 
                        background=COLOR_PRIMARY, 
                        foreground=COLOR_TEXT, 
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", 
                  background=[("selected", COLOR_PRIMARY)], 
                  foreground=[("selected", "#FFFFFF")])
                  
        # Progressbar styling
        style.configure("TProgressbar", 
                        thickness=18, 
                        troughcolor=BG_CARD, 
                        background=COLOR_PRIMARY, 
                        bordercolor=BG_CARD)

    def create_layout(self):
        # 1. Main Left Sidebar Frame
        self.sidebar = tk.Frame(self, bg=BG_CARD, width=240, bd=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        # Sidebar Logo Header
        logo_frame = tk.Frame(self.sidebar, bg=BG_CARD, pady=20)
        logo_frame.pack(fill="x")
        
        lbl_logo = tk.Label(logo_frame, text="⚡ SYNAPTIMESH", bg=BG_CARD, fg=COLOR_PRIMARY, font=("Segoe UI", 16, "bold"))
        lbl_logo.pack(anchor="w", padx=20)
        lbl_logo_sub = tk.Label(logo_frame, text="BCI Control Suite", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9, "italic"))
        lbl_logo_sub.pack(anchor="w", padx=20)
        
        # Divider line
        div = tk.Frame(self.sidebar, bg="#334155", height=1)
        div.pack(fill="x", padx=15, pady=5)
        
        # Navigation Buttons container
        self.nav_buttons = []
        self.tabs_list = [
            ("Overview", self.create_overview_tab),
            ("Live Logs", self.create_live_logs_tab),
            ("Analytics", self.create_analytics_tab),
            ("Health Monitor", self.create_health_tab),
            ("Desktop Automation", self.create_desktop_tab),
            ("AI Assistant", self.create_ai_tab),
            ("Testing Results", self.create_testing_tab),
            ("System Status", self.create_status_tab),
            ("Calibration Editor", self.create_calibration_tab),
            ("BCI Signal Feed", self.create_bci_tab)
        ]
        
        self.nav_frame = tk.Frame(self.sidebar, bg=BG_CARD)
        self.nav_frame.pack(fill="both", expand=True, pady=10)
        
        for idx, (name, _) in enumerate(self.tabs_list):
            btn = tk.Button(self.nav_frame, text=f"  {name}", bg=BG_CARD, fg=COLOR_TEXT, 
                            font=("Segoe UI", 10, "bold"), bd=0, anchor="w", height=2,
                            activebackground="#334155", activeforeground=COLOR_TEXT,
                            cursor="hand2", command=lambda i=idx: self.select_tab(i))
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons.append(btn)
            
        # Sidebar Footer for Telemetry
        self.footer = tk.Frame(self.sidebar, bg=BG_CARD, pady=15)
        self.footer.pack(fill="x", side="bottom")
        self.lbl_uptime = tk.Label(self.footer, text="Uptime: 00:00:00", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9))
        self.lbl_uptime.pack(anchor="w", padx=20)
        self.lbl_mode = tk.Label(self.footer, text="Mode: SIMULATION", bg=BG_CARD, fg=COLOR_SUCCESS, font=("Segoe UI", 9, "bold"))
        self.lbl_mode.pack(anchor="w", padx=20, pady=(3, 0))

        # 2. Main Right Body Content Container
        self.main_body = tk.Frame(self, bg=BG_MAIN)
        self.main_body.pack(side="right", fill="both", expand=True)
        
        # Create all subframes inside the main body
        self.tab_frames = []
        for _, creator_func in self.tabs_list:
            frame = tk.Frame(self.main_body, bg=BG_MAIN)
            creator_func(frame)
            self.tab_frames.append(frame)
            
        # Select first tab by default
        self.select_tab(0)

    def select_tab(self, index):
        # Hide all frames
        for f in self.tab_frames:
            f.pack_forget()
            
        # Show selected frame
        self.tab_frames[index].pack(fill="both", expand=True, padx=20, pady=20)
        
        # Stylize buttons (active vs inactive)
        for idx, btn in enumerate(self.nav_buttons):
            if idx == index:
                btn.config(bg="#334155", fg=COLOR_PRIMARY)
            else:
                btn.config(bg=BG_CARD, fg=COLOR_TEXT)
                
        # Trigger specific tab updates on switch
        if index == 1: # Live Logs
            self.refresh_log_channels()
        elif index == 2: # Analytics
            self.refresh_analytics_table()
        elif index == 3: # Health Monitor
            self.refresh_health_monitor()
        elif index == 6: # Testing Results
            self.refresh_testing_table()
        elif index == 8: # Calibration Editor
            self.load_calibration_to_gui()
        elif index == 9: # BCI Signal Feed
            self.refresh_bci_table()

    # --- TAB CREATORS & HANDLERS ---
    
    # 1. OVERVIEW TAB
    def create_overview_tab(self, parent):
        # Header title
        lbl_title = tk.Label(parent, text="SynaptiMesh System Overview", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        # Row 1: Command dispatch console card
        disp_card = tk.LabelFrame(parent, text=" Command Router Input Dispatcher ", bg=BG_CARD, fg=COLOR_PRIMARY, 
                                  font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=15, pady=15)
        disp_card.pack(fill="x", pady=(0, 20))
        
        tk.Label(disp_card, text="EEG / Keyboard Signal Input Command:", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10)).pack(anchor="w")
        
        input_frame = tk.Frame(disp_card, bg=BG_CARD)
        input_frame.pack(fill="x", pady=10)
        
        self.ent_command = tk.Entry(input_frame, bg=BG_MAIN, fg=COLOR_TEXT, insertbackground=COLOR_TEXT,
                                    font=("Segoe UI", 11), borderwidth=1, relief="solid")
        self.ent_command.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 10))
        self.ent_command.bind("<Return>", lambda e: self.dispatch_input_command())
        
        # Dispatch button
        self.btn_dispatch = tk.Button(input_frame, text="Route Command", bg=COLOR_PRIMARY, fg="#FFFFFF",
                                      activebackground="#2563EB", activeforeground="#FFFFFF",
                                      font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", padx=20,
                                      command=self.dispatch_input_command)
        self.btn_dispatch.pack(side="right")
        
        # Checkbox & Simulator Options
        opt_frame = tk.Frame(disp_card, bg=BG_CARD)
        opt_frame.pack(fill="x")
        
        chk_sim = tk.Checkbutton(opt_frame, text="Enable Simulator Mode (Safe Testing)", variable=self.simulation_mode,
                                 bg=BG_CARD, fg=COLOR_TEXT, activebackground=BG_CARD, activeforeground=COLOR_TEXT,
                                 selectcolor=BG_MAIN, font=("Segoe UI", 9), command=self.on_toggle_simulator)
        chk_sim.pack(side="left")
        
        self.lbl_dispatch_status = tk.Label(opt_frame, text="System Idle", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9, "italic"))
        self.lbl_dispatch_status.pack(side="right")
        
        # Row 2: Analytics Cards Grid (4 Cards)
        cards_frame = tk.Frame(parent, bg=BG_MAIN)
        cards_frame.pack(fill="x", pady=10)
        
        # Define 4 columns
        cards_frame.grid_columnconfigure(0, weight=1, uniform="group1")
        cards_frame.grid_columnconfigure(1, weight=1, uniform="group1")
        cards_frame.grid_columnconfigure(2, weight=1, uniform="group1")
        cards_frame.grid_columnconfigure(3, weight=1, uniform="group1")
        
        # Card 1: Processed
        c1 = tk.Frame(cards_frame, bg=BG_CARD, bd=1, relief="solid")
        c1.grid(row=0, column=0, padx=5, sticky="nsew")
        tk.Label(c1, text="TOTAL ROUTED", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9, "bold")).pack(pady=(15, 5))
        self.lbl_card_total = tk.Label(c1, text="0", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 24, "bold"))
        self.lbl_card_total.pack(pady=(0, 15))
        
        # Card 2: Success
        c2 = tk.Frame(cards_frame, bg=BG_CARD, bd=1, relief="solid")
        c2.grid(row=0, column=1, padx=5, sticky="nsew")
        tk.Label(c2, text="SUCCESSFUL", bg=BG_CARD, fg=COLOR_SUCCESS, font=("Segoe UI", 9, "bold")).pack(pady=(15, 5))
        self.lbl_card_success = tk.Label(c2, text="0", bg=BG_CARD, fg=COLOR_SUCCESS, font=("Segoe UI", 24, "bold"))
        self.lbl_card_success.pack(pady=(0, 15))
        
        # Card 3: Failed
        c3 = tk.Frame(cards_frame, bg=BG_CARD, bd=1, relief="solid")
        c3.grid(row=0, column=2, padx=5, sticky="nsew")
        tk.Label(c3, text="FAILED/REJECTED", bg=BG_CARD, fg=COLOR_ERROR, font=("Segoe UI", 9, "bold")).pack(pady=(15, 5))
        self.lbl_card_failed = tk.Label(c3, text="0", bg=BG_CARD, fg=COLOR_ERROR, font=("Segoe UI", 24, "bold"))
        self.lbl_card_failed.pack(pady=(0, 15))
        
        # Card 4: Success Rate
        c4 = tk.Frame(cards_frame, bg=BG_CARD, bd=1, relief="solid")
        c4.grid(row=0, column=3, padx=5, sticky="nsew")
        tk.Label(c4, text="SUCCESS RATE", bg=BG_CARD, fg=COLOR_PRIMARY, font=("Segoe UI", 9, "bold")).pack(pady=(15, 5))
        self.lbl_card_rate = tk.Label(c4, text="0.0%", bg=BG_CARD, fg=COLOR_PRIMARY, font=("Segoe UI", 24, "bold"))
        self.lbl_card_rate.pack(pady=(0, 15))

    def on_toggle_simulator(self):
        is_sim = self.simulation_mode.get()
        if is_sim:
            self.lbl_mode.config(text="Mode: SIMULATION", fg=COLOR_SUCCESS)
            logger_framework.log("Automation", "Simulator mode enabled in dashboard Settings.")
        else:
            self.lbl_mode.config(text="Mode: REAL (ACTIVE)", fg=COLOR_WARNING)
            logger_framework.log("Automation", "WARNING: Real Mode activated. System inputs will take control.", "WARNING")

    def dispatch_input_command(self):
        cmd = self.ent_command.get().strip()
        if not cmd:
            return
            
        self.btn_dispatch.config(state="disabled")
        self.lbl_dispatch_status.config(text="Processing command routing...", fg=COLOR_WARNING)
        
        def run():
            res = router.route_command(cmd, self.simulation_mode.get())
            self.processed_count += len(res["results"])
            
            success_inc = sum(1 for r in res["results"] if r["status"] == "success")
            fail_inc = sum(1 for r in res["results"] if r["status"] in ["failed", "rejected", "invalid_schema"])
            
            self.success_count += success_inc
            self.failed_count += fail_inc
            
            self.after(0, lambda: self.finish_dispatch(res))
            
        threading.Thread(target=run, daemon=True).start()

    def finish_dispatch(self, response):
        self.btn_dispatch.config(state="normal")
        self.ent_command.delete(0, tk.END)
        
        status = response.get("status", "failed")
        latency = response.get("latency_ms", 0.0)
        
        if status == "success":
            color = COLOR_SUCCESS
            msg = f"Routed successfully in {latency:.2f}ms"
        elif status == "cooldown":
            color = COLOR_WARNING
            msg = f"Duplicate blocked (1.5s cooldown)"
        else:
            color = COLOR_ERROR
            msg = f"Rejected or execution failed ({latency:.2f}ms)"
            
        self.lbl_dispatch_status.config(text=msg, fg=color)
        self.update_card_stats()
        
    def update_card_stats(self):
        self.lbl_card_total.config(text=str(self.processed_count))
        self.lbl_card_success.config(text=str(self.success_count))
        self.lbl_card_failed.config(text=str(self.failed_count))
        
        rate = 0.0
        if self.processed_count > 0:
            rate = (self.success_count / self.processed_count) * 100.0
        self.lbl_card_rate.config(text=f"{rate:.1f}%")

    # 2. LIVE LOGS TAB
    def create_live_logs_tab(self, parent):
        lbl_title = tk.Label(parent, text="Real-Time System Log Monitor", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        ctrl_frame = tk.Frame(parent, bg=BG_MAIN)
        ctrl_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(ctrl_frame, text="Select Log Channel: ", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 10, "bold")).pack(side="left")
        
        channels = [ch.upper() for ch in logger_framework.CHANNELS.keys()]
        self.cmb_channels = ttk.Combobox(ctrl_frame, values=channels, state="readonly", width=20)
        self.cmb_channels.pack(side="left", padx=10)
        self.cmb_channels.set(channels[0])
        self.cmb_channels.bind("<<ComboboxSelected>>", lambda e: self.update_log_content())
        
        btn_clear = tk.Button(ctrl_frame, text="Clear Visual Logs", bg="#475569", fg="#FFFFFF",
                              activebackground="#334155", font=("Segoe UI", 9), borderwidth=0, cursor="hand2", padx=15,
                              command=self.clear_visual_logs)
        btn_clear.pack(side="right")
        
        # Text display area
        self.txt_logs = scrolledtext.ScrolledText(parent, bg="#020617", fg=COLOR_SUCCESS, 
                                                  font=("Consolas", 10), insertbackground=COLOR_TEXT,
                                                  borderwidth=1, relief="solid")
        self.txt_logs.pack(fill="both", expand=True)
        
        # Start log file polling loop
        self.log_poller_active = True
        self.poll_log_files()

    def refresh_log_channels(self):
        self.update_log_content()

    def clear_visual_logs(self):
        self.txt_logs.config(state="normal")
        self.txt_logs.delete("1.0", tk.END)
        self.txt_logs.config(state="disabled")

    def update_log_content(self):
        self.txt_logs.config(state="normal")
        self.txt_logs.delete("1.0", tk.END)
        
        channel = self.cmb_channels.get().lower()
        filename = logger_framework.CHANNELS.get(channel, "general.txt")
        filepath = os.path.join(logger_framework.LOGS_DIR, filename)
        
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    lines = f.readlines()[-100:] # Show last 100 lines
                self.txt_logs.insert(tk.END, "".join(lines))
            except Exception as e:
                self.txt_logs.insert(tk.END, f"Error reading log file: {e}")
        else:
            self.txt_logs.insert(tk.END, f"No entries recorded for channel: {channel.upper()}")
            
        self.txt_logs.config(state="disabled")
        self.txt_logs.see(tk.END)

    def poll_log_files(self):
        if not hasattr(self, "txt_logs"):
            return
            
        # Poll and check if there's new content if active
        if self.log_poller_active and self.main_body.winfo_ismapped():
            # Check active tab. Index 1 is Live Logs
            if self.tab_frames[1].winfo_manager() == "pack":
                self.update_log_content()
                
        self.after(1000, self.poll_log_files)

    # 3. ANALYTICS TAB
    def create_analytics_tab(self, parent):
        lbl_title = tk.Label(parent, text="Integration Analytics & Routing Metrics", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        ctrl_frame = tk.Frame(parent, bg=BG_MAIN)
        ctrl_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(ctrl_frame, text="Logged routing latency logs for last 100 events", bg=BG_MAIN, fg=COLOR_MUTED, font=("Segoe UI", 10, "italic")).pack(side="left")
        
        btn_refresh = tk.Button(ctrl_frame, text="Force Refresh", bg=COLOR_PRIMARY, fg="#FFFFFF",
                                activebackground="#2563EB", font=("Segoe UI", 9, "bold"), borderwidth=0, cursor="hand2", padx=15,
                                command=self.refresh_analytics_table)
        btn_refresh.pack(side="right")
        
        # Scrollable Treeview table
        tbl_frame = tk.Frame(parent, bg=BG_MAIN)
        tbl_frame.pack(fill="both", expand=True)
        
        cols = ("Timestamp", "Module Domain", "Query String", "Router Status", "Latency (ms)")
        self.tbl_analytics = ttk.Treeview(tbl_frame, columns=cols, show="headings", selectmode="browse")
        
        # Scrollbars
        vsb = ttk.Scrollbar(tbl_frame, orient="vertical", command=self.tbl_analytics.yview)
        hsb = ttk.Scrollbar(tbl_frame, orient="horizontal", command=self.tbl_analytics.xview)
        self.tbl_analytics.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tbl_analytics.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tbl_frame.grid_columnconfigure(0, weight=1)
        tbl_frame.grid_rowconfigure(0, weight=1)
        
        # Set headings and width
        for c in cols:
            self.tbl_analytics.heading(c, text=c)
            
        self.tbl_analytics.column("Timestamp", width=180, anchor="center")
        self.tbl_analytics.column("Module Domain", width=120, anchor="center")
        self.tbl_analytics.column("Query String", width=350, anchor="w")
        self.tbl_analytics.column("Router Status", width=100, anchor="center")
        self.tbl_analytics.column("Latency (ms)", width=100, anchor="center")
        
        self.refresh_analytics_table()

    def refresh_analytics_table(self):
        # Clear existing rows
        for row in self.tbl_analytics.get_children():
            self.tbl_analytics.delete(row)
            
        # Load entries from router history
        history = router.get_analytics_history()
        for idx, item in enumerate(reversed(history)):
            # Determine color tags or just insert
            self.tbl_analytics.insert("", tk.END, iid=str(idx), values=(
                item["timestamp"],
                item["module"],
                item["query"],
                item["status"],
                item["latency"]
            ))

    # 4. HEALTH MONITOR TAB
    def create_health_tab(self, parent):
        lbl_title = tk.Label(parent, text="System Hardware & Registry Diagnostics", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        # Main area splits into left checklist and right hardware bars
        body_frame = tk.Frame(parent, bg=BG_MAIN)
        body_frame.pack(fill="both", expand=True)
        
        # Left Panel (Checklist States)
        left_panel = tk.LabelFrame(body_frame, text=" Subsystem Health Status ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                   font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=15, pady=15)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.subsystems = [
            ("Command Routing Daemon", True),
            ("Asynchronous Log Queue", True),
            ("Desktop Automator Handler", True),
            ("Media Controller System", True),
            ("Robot Navigation Simulator", True),
            ("Troubleshooting AI Assistant", True),
            ("Google Calendar Mock Interface", True),
            ("Outlook COM Client Integration", desktop_module.win32 is not None)
        ]
        
        self.health_dots = []
        for name, healthy in self.subsystems:
            row = tk.Frame(left_panel, bg=BG_CARD, pady=5)
            row.pack(fill="x")
            
            # Canvas dot
            dot = tk.Canvas(row, width=15, height=15, bg=BG_CARD, highlightthickness=0)
            dot.pack(side="left", padx=(0, 10))
            color = COLOR_SUCCESS if healthy else COLOR_WARNING
            dot.create_oval(2, 2, 13, 13, fill=color, outline="")
            self.health_dots.append((dot, healthy))
            
            lbl_name = tk.Label(row, text=name, bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10))
            lbl_name.pack(side="left")
            
            status_text = "Operational" if healthy else "API Missing"
            lbl_status = tk.Label(row, text=status_text, bg=BG_CARD, fg=color, font=("Segoe UI", 9, "bold"))
            lbl_status.pack(side="right")
            
        # Right Panel (Hardware Telemetry)
        right_panel = tk.LabelFrame(body_frame, text=" Telemetry Resource Logs ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                    font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=15, pady=15)
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Hardware widgets
        tk.Label(right_panel, text="CPU Core Load", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 2))
        self.pbar_cpu = ttk.Progressbar(right_panel, mode="determinate")
        self.pbar_cpu.pack(fill="x", pady=(0, 10))
        self.lbl_cpu = tk.Label(right_panel, text="0.0%", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9))
        self.lbl_cpu.pack(anchor="e")
        
        tk.Label(right_panel, text="RAM Memory Load", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 2))
        self.pbar_ram = ttk.Progressbar(right_panel, mode="determinate")
        self.pbar_ram.pack(fill="x", pady=(0, 10))
        self.lbl_ram = tk.Label(right_panel, text="0.0%", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9))
        self.lbl_ram.pack(anchor="e")
        
        tk.Label(right_panel, text="Disk System Volume Capacity", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 2))
        self.pbar_disk = ttk.Progressbar(right_panel, mode="determinate")
        self.pbar_disk.pack(fill="x", pady=(0, 10))
        self.lbl_disk = tk.Label(right_panel, text="0.0%", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9))
        self.lbl_disk.pack(anchor="e")
        
        # Module Registries
        reg_frame = tk.Frame(right_panel, bg=BG_CARD, pady=10)
        reg_frame.pack(fill="x", side="bottom")
        
        div2 = tk.Frame(reg_frame, bg="#334155", height=1)
        div2.pack(fill="x", pady=10)
        
        self.lbl_threads = tk.Label(reg_frame, text=f"Active System Daemon Threads: {threading.active_count()}", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 9, "bold"))
        self.lbl_threads.pack(anchor="w")
        
        lbl_version = tk.Label(reg_frame, text="SynaptiMesh Platform: v1.0.4-Build2026", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9))
        lbl_version.pack(anchor="w", pady=2)
        
        self.health_poller_active = True
        self.poll_health_telemetry()

    def refresh_health_monitor(self):
        # Update thread count registry
        if hasattr(self, "lbl_threads"):
            self.lbl_threads.config(text=f"Active System Daemon Threads: {threading.active_count()}")
        self.update_health_indicators()

    def update_health_indicators(self):
        # Check if outlook COM client is healthy dynamically if state changed
        is_outlook_healthy = desktop_module.win32 is not None
        dot, healthy = self.health_dots[-1]
        dot.delete("all")
        color = COLOR_SUCCESS if is_outlook_healthy else COLOR_WARNING
        dot.create_oval(2, 2, 13, 13, fill=color, outline="")

    def poll_health_telemetry(self):
        if not hasattr(self, "pbar_cpu"):
            return
            
        if self.health_poller_active and self.main_body.winfo_ismapped():
            # Only read psutil if health tab is drawn to avoid waste cpu
            if self.tab_frames[3].winfo_manager() == "pack":
                try:
                    cpu_percent = psutil.cpu_percent()
                    ram = psutil.virtual_memory()
                    disk = psutil.disk_usage("/")
                    
                    self.pbar_cpu.config(value=cpu_percent)
                    self.lbl_cpu.config(text=f"{cpu_percent:.1f}% load")
                    
                    self.pbar_ram.config(value=ram.percent)
                    self.lbl_ram.config(text=f"{ram.percent:.1f}% used ({ram.used/(1024**3):.1f} GB / {ram.total/(1024**3):.1f} GB)")
                    
                    self.pbar_disk.config(value=disk.percent)
                    self.lbl_disk.config(text=f"{disk.percent:.1f}% capacity ({disk.used/(1024**3):.1f} GB / {disk.total/(1024**3):.1f} GB)")
                except Exception as e:
                    # Fallback to dummy data if error
                    self.pbar_cpu.config(value=5.0)
                    self.lbl_cpu.config(text="5.0% load (fallback)")
                    self.pbar_ram.config(value=40.0)
                    self.lbl_ram.config(text="40.0% used (fallback)")
                    self.pbar_disk.config(value=60.0)
                    self.lbl_disk.config(text="60.0% capacity (fallback)")
                    
                self.lbl_threads.config(text=f"Active System Daemon Threads: {threading.active_count()}")
                
        self.after(2000, self.poll_health_telemetry)

    # 5. DESKTOP AUTOMATION TAB
    def create_desktop_tab(self, parent):
        lbl_title = tk.Label(parent, text="Visual Desktop Automations Console", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        # 3-column scrollable grid frame
        grid_canvas = tk.Canvas(parent, bg=BG_MAIN, bd=0, highlightthickness=0)
        grid_canvas.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=grid_canvas.yview)
        scrollbar.pack(side="right", fill="y")
        grid_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.cards_grid = tk.Frame(grid_canvas, bg=BG_MAIN)
        grid_canvas.create_window((0, 0), window=self.cards_grid, anchor="nw")
        
        self.cards_grid.bind("<Configure>", lambda e: grid_canvas.configure(scrollregion=grid_canvas.bbox("all")))
        
        # Define 3 column weights
        self.cards_grid.grid_columnconfigure(0, weight=1, uniform="desktop_col")
        self.cards_grid.grid_columnconfigure(1, weight=1, uniform="desktop_col")
        self.cards_grid.grid_columnconfigure(2, weight=1, uniform="desktop_col")
        
        automations = [
            ("Calculator", "1. Calculator Automator", "Launches calc.exe, writes expressions (56789*234+98765, sqrt(987654), 456*789/23+999, 12345*6789-45678), solves, copies answers, terminates Calculator."),
            ("Calendar", "2. Google Calendar", "Opens local calendar_mock.html, navigates fields using Tabs, types event title/date/time, saves Ctrl+S for 3 random days, closes window."),
            ("Notepad", "3. Notepad Writer", "Opens notepad.exe, types detailed 500+ word system report letter-by-letter, saves to Downloads folder, terminates notepad.exe."),
            ("VS Code", "4. VS Code Developer", "Deletes existing code on Desktop, opens blank VS Code, creates new python file, types largest-number algorithm, saves to Desktop, runs in terminal, closes VS Code."),
            ("Explorer", "5. File Explorer", "Opens explorer.exe to Downloads, writes sample PDF document, starts PDF viewer for 5s, closes Explorer and PDF viewer window handles."),
            ("Outlook", "6. Outlook drafts", "Invokes Outlook via COM client, builds 5 distinct drafts (sick leave, promotion, annual leave, project status, demo), saves to Drafts folder."),
            ("Chrome", "7. Chrome Searcher", "Opens Cricbuzz live score, checks it, closes tab. Opens W3Schools Python, JavaScript, and HTML tutorials sequentially, scrolls, closes tab."),
            ("YouTube", "8. YouTube player", "Opens YouTube, unfocuses, search play sequentially for 'songs', 'python tutorial', and '5 minute crafts', bypasses ad spaces, closes tab.")
        ]
        
        self.auto_buttons = {}
        for idx, (code_name, display_title, desc) in enumerate(automations):
            row = idx // 3
            col = idx % 3
            
            card = tk.LabelFrame(self.cards_grid, text=f"  {display_title}  ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                  font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=10, pady=10)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            
            lbl_desc = tk.Label(card, text=desc, bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 9),
                                 wraplength=280, justify="left", anchor="nw")
            lbl_desc.pack(fill="both", expand=True, pady=(0, 10))
            
            btn_run = tk.Button(card, text="Run Automation", bg=COLOR_PRIMARY, fg="#FFFFFF",
                                activebackground="#2563EB", activeforeground="#FFFFFF",
                                font=("Segoe UI", 9, "bold"), borderwidth=0, cursor="hand2", pady=6)
            btn_run.pack(fill="x", side="bottom")
            btn_run.config(command=lambda name=code_name, b=btn_run: self.trigger_automation(name, b))
            
            self.auto_buttons[code_name] = btn_run

    def trigger_automation(self, name, button_widget):
        button_widget.config(state="disabled", text="Running...")
        logger_framework.log("Automation", f"Initiated automation card: {name}")
        
        def run():
            # Pass name to desktop router
            success, msg = desktop_module.execute_desktop_command(name, self.simulation_mode.get())
            
            # Update counters
            self.processed_count += 1
            if success:
                self.success_count += 1
            else:
                self.failed_count += 1
                
            self.after(0, lambda: self.finish_automation_run(button_widget, success, msg))
            
        threading.Thread(target=run, daemon=True).start()

    def finish_automation_run(self, button_widget, success, message):
        button_widget.config(state="normal", text="Run Automation")
        self.update_card_stats()
        
        # Display completion box
        if success:
            messagebox.showinfo("Automation Success", message)
        else:
            messagebox.showerror("Automation Failed", message)

    # 6. AI ASSISTANT & CHAT TAB
    def create_ai_tab(self, parent):
        lbl_title = tk.Label(parent, text="SynaptiMesh AI Troubleshooting Engine", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        # Split screen into left chat area and right suggestions pane
        paned = tk.Frame(parent, bg=BG_MAIN)
        paned.pack(fill="both", expand=True)
        
        # Left Panel (Chat Interface)
        chat_panel = tk.Frame(paned, bg=BG_MAIN)
        chat_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.txt_chat = scrolledtext.ScrolledText(chat_panel, bg="#020617", fg=COLOR_TEXT, 
                                                  font=("Segoe UI", 10), insertbackground=COLOR_TEXT,
                                                  borderwidth=1, relief="solid")
        self.txt_chat.pack(fill="both", expand=True, pady=(0, 10))
        self.txt_chat.config(state="disabled")
        
        # Formatting styles in chat text
        self.txt_chat.tag_configure("user", foreground=COLOR_PRIMARY, font=("Segoe UI", 10, "bold"))
        self.txt_chat.tag_configure("ai", foreground=COLOR_TEXT)
        self.txt_chat.tag_configure("system", foreground=COLOR_SUCCESS, font=("Segoe UI", 9, "italic"))
        
        self.append_chat_message("AI", "Hello! I am the SynaptiMesh Troubleshooting Assistant. You can ask me how to calibrate weights, why router latency is high, or how to handle automation failures.")
        
        # Chat Entry frame
        entry_frame = tk.Frame(chat_panel, bg=BG_MAIN)
        entry_frame.pack(fill="x")
        
        self.ent_chat = tk.Entry(entry_frame, bg=BG_CARD, fg=COLOR_TEXT, insertbackground=COLOR_TEXT,
                                 font=("Segoe UI", 11), borderwidth=1, relief="solid")
        self.ent_chat.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 10))
        self.ent_chat.bind("<Return>", lambda e: self.send_chat_message())
        
        btn_send = tk.Button(entry_frame, text="Send Question", bg=COLOR_PRIMARY, fg="#FFFFFF",
                             activebackground="#2563EB", font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", padx=20,
                             command=self.send_chat_message)
        btn_send.pack(side="right")
        
        # Right Panel (Suggestions & Macros)
        right_panel = tk.Frame(paned, bg=BG_MAIN, width=300)
        right_panel.pack(side="right", fill="both", padx=(10, 0))
        right_panel.pack_propagate(False)
        
        # Macro runner card
        macro_card = tk.LabelFrame(right_panel, text=" Sequential Automation Macro ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                   font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=10, pady=10)
        macro_card.pack(fill="x", pady=(0, 15))
        
        tk.Label(macro_card, text="Run all 8 desktop automations sequentially:", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 9),
                 wraplength=260, justify="left").pack(anchor="w", pady=(0, 10))
        
        self.btn_macro = tk.Button(macro_card, text="Execute Macro Run", bg=COLOR_SUCCESS, fg="#FFFFFF",
                                   activebackground="#059669", font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", pady=8,
                                   command=self.run_automation_macro)
        self.btn_macro.pack(fill="x")
        
        # Recommendations Card
        self.sugg_card = tk.LabelFrame(right_panel, text=" Recommendation Alerts ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                        font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=10, pady=10)
        self.sugg_card.pack(fill="both", expand=True)
        
        self.lbl_suggestions = tk.Label(self.sugg_card, text="Scanning logs for recommendations...", bg=BG_CARD, fg=COLOR_TEXT,
                                         font=("Segoe UI", 9), justify="left", anchor="nw", wraplength=260)
        self.lbl_suggestions.pack(fill="both", expand=True)
        
        # Auto refresh suggestions
        self.refresh_ai_suggestions()

    def append_chat_message(self, sender, text):
        self.txt_chat.config(state="normal")
        if sender == "User":
            self.txt_chat.insert(tk.END, "Operator: ", "user")
            self.txt_chat.insert(tk.END, f"{text}\n\n", "ai")
        elif sender == "AI":
            self.txt_chat.insert(tk.END, "SynaptiMesh System: ", "system")
            self.txt_chat.insert(tk.END, f"{text}\n\n", "ai")
        self.txt_chat.config(state="disabled")
        self.txt_chat.see(tk.END)

    def send_chat_message(self):
        query = self.ent_chat.get().strip()
        if not query:
            return
            
        self.ent_chat.delete(0, tk.END)
        self.append_chat_message("User", query)
        
        # Respond
        response = ai_assistant.respond_to_chat(query)
        self.append_chat_message("AI", response)
        
        # Refresh dynamic alerts
        self.refresh_ai_suggestions()

    def refresh_ai_suggestions(self):
        suggs = ai_assistant.get_auto_suggestions()
        text_lines = []
        for s in suggs:
            text_lines.append(f"• {s}")
            
        text_val = "\n\n".join(text_lines)
        if hasattr(self, "lbl_suggestions"):
            self.lbl_suggestions.config(text=text_val)

    def run_automation_macro(self):
        self.btn_macro.config(state="disabled", text="Macro running...")
        logger_framework.log("Automation", "AI macro runner triggered sequential executables.")
        
        def run():
            success, msg = desktop_module.execute_desktop_command("all", self.simulation_mode.get())
            self.after(0, lambda: self.finish_macro(success, msg))
            
        threading.Thread(target=run, daemon=True).start()

    def finish_macro(self, success, message):
        self.btn_macro.config(state="normal", text="Execute Macro Run")
        if success:
            messagebox.showinfo("Macro Succeeded", "All 8 automations completed successfully.")
        else:
            messagebox.showerror("Macro Failed", f"Sequential run had errors:\n{message}")
        self.refresh_ai_suggestions()

    # 7. TESTING RESULTS TAB
    def create_testing_tab(self, parent):
        lbl_title = tk.Label(parent, text="SynaptiMesh Automated Test Suites", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        ctrl_frame = tk.Frame(parent, bg=BG_MAIN)
        ctrl_frame.pack(fill="x", pady=(0, 15))
        
        self.btn_run_tests = tk.Button(ctrl_frame, text="Run Verification Suite", bg=COLOR_PRIMARY, fg="#FFFFFF",
                                       activebackground="#2563EB", font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", padx=20, pady=6,
                                       command=self.trigger_test_runner)
        self.btn_run_tests.pack(side="left")
        
        self.lbl_test_status = tk.Label(ctrl_frame, text="Test report details will list below.", bg=BG_MAIN, fg=COLOR_MUTED, font=("Segoe UI", 10, "italic"))
        self.lbl_test_status.pack(side="left", padx=15)
        
        # Test progressbar
        self.pbar_tests = ttk.Progressbar(parent, mode="determinate")
        self.pbar_tests.pack(fill="x", pady=(0, 20))
        
        # Results table list
        tbl_frame = tk.Frame(parent, bg=BG_MAIN)
        tbl_frame.pack(fill="both", expand=True)
        
        cols = ("Test Name", "Duration (ms)", "Status", "Diagnostic Details")
        self.tbl_tests = ttk.Treeview(tbl_frame, columns=cols, show="headings", selectmode="browse")
        
        vsb = ttk.Scrollbar(tbl_frame, orient="vertical", command=self.tbl_tests.yview)
        self.tbl_tests.configure(yscrollcommand=vsb.set)
        
        self.tbl_tests.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        tbl_frame.grid_columnconfigure(0, weight=1)
        tbl_frame.grid_rowconfigure(0, weight=1)
        
        for c in cols:
            self.tbl_tests.heading(c, text=c)
            
        self.tbl_tests.column("Test Name", width=180, anchor="w")
        self.tbl_tests.column("Duration (ms)", width=110, anchor="center")
        self.tbl_tests.column("Status", width=90, anchor="center")
        self.tbl_tests.column("Diagnostic Details", width=500, anchor="w")

    def refresh_testing_table(self):
        # Read reports/stabilization_report.json if exists
        report_path = stabilization_tests.REPORT_FILE
        if not os.path.exists(report_path):
            return
            
        for row in self.tbl_tests.get_children():
            self.tbl_tests.delete(row)
            
        try:
            with open(report_path, "r", encoding="utf-8") as f:
                report = json.load(f)
                
            summary = report.get("summary", {})
            self.lbl_test_status.config(
                text=f"Report timestamp: {report.get('timestamp')[:19]} | Passed: {summary.get('passed')}/{summary.get('total_tests')}",
                fg=COLOR_SUCCESS if summary.get("failed", 0) == 0 else COLOR_WARNING
            )
            
            for idx, r in enumerate(report.get("results", [])):
                details_snippet = ", ".join(r.get("details", []))
                self.tbl_tests.insert("", tk.END, iid=str(idx), values=(
                    r["test_case"],
                    r["duration_ms"],
                    r["status"],
                    details_snippet
                ))
        except Exception as e:
            self.lbl_test_status.config(text=f"Error reading report file: {e}", fg=COLOR_ERROR)

    def trigger_test_runner(self):
        self.btn_run_tests.config(state="disabled", text="Running Tests...")
        self.pbar_tests.config(value=0)
        self.lbl_test_status.config(text="Executing parallel load & diagnostic scenarios...", fg=COLOR_WARNING)
        
        def run():
            # Perform mock server, load, and stress test
            # To update progressbar visually, we can run them in parts or simply simulate progress step increments
            # Since stabilization_tests.run_all_tests() runs 5 scenarios, we can mock visual progress
            self.after(500, lambda: self.pbar_tests.config(value=20))
            time.sleep(0.5)
            self.after(0, lambda: self.pbar_tests.config(value=40))
            time.sleep(0.5)
            self.after(0, lambda: self.pbar_tests.config(value=60))
            
            # Execute actual tests
            report = stabilization_tests.run_all_tests()
            
            self.after(0, lambda: self.pbar_tests.config(value=100))
            self.after(0, lambda: self.finish_test_run(report))
            
        threading.Thread(target=run, daemon=True).start()

    def finish_test_run(self, report):
        self.btn_run_tests.config(state="normal", text="Run Verification Suite")
        self.refresh_testing_table()
        
        summary = report.get("summary", {})
        passed = summary.get("passed", 0)
        failed = summary.get("failed", 0)
        
        msg = f"Testing complete. Passed: {passed}, Failed: {failed}."
        if failed == 0:
            messagebox.showinfo("Tests Passed", msg)
        else:
            messagebox.showwarning("Test Failures", msg + "\nCheck diagnostics details table.")

    # 8. SYSTEM STATUS & BRAINWAVE OSCILLOSCOPE TAB
    def create_status_tab(self, parent):
        lbl_title = tk.Label(parent, text="EEG Signal Scope & Navigation Compass", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        # Flex body split side-by-side
        canvas_frame = tk.Frame(parent, bg=BG_MAIN)
        canvas_frame.pack(fill="both", expand=True)
        
        # Left Canvas: Scope graph
        scope_card = tk.LabelFrame(canvas_frame, text=" Live EEG Brainwave Frequency Scope ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                   font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=10, pady=10)
        scope_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.scope_canvas = tk.Canvas(scope_card, bg="#020617", bd=0, highlightthickness=1, highlightbackground="#334155")
        self.scope_canvas.pack(fill="both", expand=True)
        
        # Right Canvas: EEG directional compass & telemetry
        comp_card = tk.LabelFrame(canvas_frame, text=" Predicted Focus Compass ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                  font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=10, pady=10)
        comp_card.pack(side="right", fill="both", padx=(10, 0))
        
        self.comp_canvas = tk.Canvas(comp_card, bg="#020617", width=260, height=260, bd=0, highlightthickness=1, highlightbackground="#334155")
        self.comp_canvas.pack(pady=10)
        
        self.lbl_comp_telemetry = tk.Label(comp_card, text="Coordinates: (0.00, 0.00)\nHeading: 0.0° (EAST)", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10, "bold"), justify="center")
        self.lbl_comp_telemetry.pack(pady=10)
        
        # Animation phase variables
        self.anim_phase = 0.0

    def animate_eeg_tick(self):
        # 1. Animate oscilloscope waves
        if hasattr(self, "scope_canvas") and self.main_body.winfo_ismapped() and self.tab_frames[7].winfo_manager() == "pack":
            canvas = self.scope_canvas
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            
            if w > 10 and h > 10:
                canvas.delete("all")
                
                # Draw gridlines
                for grid_x in range(0, w, 40):
                    canvas.create_line(grid_x, 0, grid_x, h, fill="#1E293B", width=1)
                for grid_y in range(0, h, 40):
                    canvas.create_line(0, grid_y, w, grid_y, fill="#1E293B", width=1)
                    
                # We draw 4 wave signals: Alpha, Beta, Gamma, Theta
                signals = [
                    ("Alpha Wave (8-12 Hz)", COLOR_PRIMARY, 1.2, 20.0, 1.0),
                    ("Beta Wave (12-30 Hz)", COLOR_SUCCESS, 2.5, 12.0, 1.5),
                    ("Gamma Wave (30-100 Hz)", COLOR_ERROR, 5.0, 6.0, 2.0),
                    ("Theta Wave (4-7 Hz)", COLOR_WARNING, 0.5, 30.0, 0.5)
                ]
                
                self.anim_phase += 0.05
                
                for idx, (label, color, freq, amp, speed) in enumerate(signals):
                    # Compute baseline vertical centers
                    baseline = (h / 5) * (idx + 1)
                    
                    points = []
                    for screen_x in range(0, w, 2):
                        # Convert screen X to mathematical angle phase
                        theta = (screen_x * freq * 0.05) - (self.anim_phase * speed)
                        # Add a tiny secondary frequency for natural EEG jitter
                        jitter = 4.0 * math.sin(screen_x * 0.2 + self.anim_phase * 2.0)
                        screen_y = baseline + (amp * math.sin(theta)) + jitter
                        points.append((screen_x, screen_y))
                        
                    # Draw polyline
                    for p_idx in range(len(points)-1):
                        canvas.create_line(points[p_idx][0], points[p_idx][1], 
                                           points[p_idx+1][0], points[p_idx+1][1], 
                                           fill=color, width=1.5)
                        
                    # Draw label on the wave baseline
                    canvas.create_text(50, baseline - 15, text=label, fill=COLOR_MUTED, font=("Segoe UI", 8, "bold"), anchor="w")

        # 2. Update navigation compass
        if hasattr(self, "comp_canvas") and self.main_body.winfo_ismapped() and self.tab_frames[7].winfo_manager() == "pack":
            canvas = self.comp_canvas
            # Clear previous needle
            canvas.delete("all")
            
            # Dimensions
            cx, cy = 130, 130
            radius = 100
            
            # Draw outer circle and markings
            canvas.create_oval(cx-radius, cy-radius, cx+radius, cy+radius, outline="#334155", width=2)
            canvas.create_oval(cx-radius-5, cy-radius-5, cx+radius+5, cy+radius+5, outline=COLOR_PRIMARY, width=1)
            
            # Compass markings
            canvas.create_text(cx, cy-radius+15, text="N", fill=COLOR_TEXT, font=("Segoe UI", 10, "bold"))
            canvas.create_text(cx+radius-15, cx, text="E", fill=COLOR_TEXT, font=("Segoe UI", 10, "bold"))
            canvas.create_text(cx, cy+radius-15, text="S", fill=COLOR_TEXT, font=("Segoe UI", 10, "bold"))
            canvas.create_text(cx-radius+15, cx, text="W", fill=COLOR_TEXT, font=("Segoe UI", 10, "bold"))
            
            # Retrieve heading angle from Navigation Module (theta is in degrees)
            state = navigation_module.get_robot_state()
            rx = state["x"]
            ry = state["y"]
            heading_deg = state["theta"]
            
            # In standard navigation, 0 deg is E, 90 is N, 180 is W, 270 is S.
            # On canvas, standard trigonometry maps x = cos, y = -sin (since y axis goes down).
            rad = math.radians(heading_deg)
            arrow_x = cx + (radius - 20) * math.cos(rad)
            arrow_y = cy - (radius - 20) * math.sin(rad) # subtract because Tkinter Y grows down
            
            # Draw heading pointer
            canvas.create_line(cx, cy, arrow_x, arrow_y, fill=COLOR_ERROR, width=3, arrow="last")
            canvas.create_oval(cx-6, cy-6, cx+6, cy+6, fill="#FFFFFF", outline="")
            
            # Compass card labels text
            # Determine direction label
            if (337.5 <= heading_deg <= 360) or (0 <= heading_deg < 22.5): dir_str = "EAST"
            elif 22.5 <= heading_deg < 67.5: dir_str = "NORTH-EAST"
            elif 67.5 <= heading_deg < 112.5: dir_str = "NORTH"
            elif 112.5 <= heading_deg < 157.5: dir_str = "NORTH-WEST"
            elif 157.5 <= heading_deg < 202.5: dir_str = "WEST"
            elif 202.5 <= heading_deg < 247.5: dir_str = "SOUTH-WEST"
            elif 247.5 <= heading_deg < 292.5: dir_str = "SOUTH"
            else: dir_str = "SOUTH-EAST"
            
            self.lbl_comp_telemetry.config(
                text=f"Robot Coordinates: ({rx:.2f}, {ry:.2f})\nHeading direction: {heading_deg:.1f}° ({dir_str})"
            )
            
        self.after(50, self.animate_eeg_tick)

    # 9. CALIBRATION EDITOR TAB
    def create_calibration_tab(self, parent):
        lbl_title = tk.Label(parent, text="SynaptiMesh BCI Calibration Settings", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        editor_card = tk.LabelFrame(parent, text=" Domain Multiplier Configuration ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                     font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=25, pady=25)
        editor_card.pack(fill="x", pady=10)
        
        tk.Label(editor_card, text="Modify classification sensitivity weights below. Scaling factors adjust confidence thresholds.",
                 bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9, "italic")).pack(anchor="w", pady=(0, 20))
        
        # Desktop Slider
        tk.Label(editor_card, text="Desktop Domain Weight (desktop_module)", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.sld_desktop = tk.Scale(editor_card, from_=0.0, to=2.0, resolution=0.05, orient="horizontal",
                                     bg=BG_CARD, fg=COLOR_TEXT, troughcolor=BG_MAIN, highlightthickness=0,
                                     activebackground=COLOR_PRIMARY)
        self.sld_desktop.pack(fill="x", pady=(5, 15))
        
        # Media Slider
        tk.Label(editor_card, text="Media Domain Weight (media_module)", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.sld_media = tk.Scale(editor_card, from_=0.0, to=2.0, resolution=0.05, orient="horizontal",
                                   bg=BG_CARD, fg=COLOR_TEXT, troughcolor=BG_MAIN, highlightthickness=0,
                                   activebackground=COLOR_PRIMARY)
        self.sld_media.pack(fill="x", pady=(5, 15))
        
        # Navigation Slider
        tk.Label(editor_card, text="Navigation Domain Weight (navigation_module)", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.sld_navigation = tk.Scale(editor_card, from_=0.0, to=2.0, resolution=0.05, orient="horizontal",
                                       bg=BG_CARD, fg=COLOR_TEXT, troughcolor=BG_MAIN, highlightthickness=0,
                                       activebackground=COLOR_PRIMARY)
        self.sld_navigation.pack(fill="x", pady=(5, 20))
        
        # Save Button
        btn_save_config = tk.Button(editor_card, text="Save Calibration to Disk", bg=COLOR_PRIMARY, fg="#FFFFFF",
                                    activebackground="#2563EB", font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", pady=8,
                                    command=self.save_calibration_to_disk)
        btn_save_config.pack(fill="x")

    def load_calibration_to_gui(self):
        weights = router.load_calibration_weights()
        if hasattr(self, "sld_desktop"):
            self.sld_desktop.set(weights.get("desktop", 1.0))
        if hasattr(self, "sld_media"):
            self.sld_media.set(weights.get("media", 1.0))
        if hasattr(self, "sld_navigation"):
            self.sld_navigation.set(weights.get("navigation", 1.0))

    def save_calibration_to_disk(self):
        config = {
            "desktop": float(self.sld_desktop.get()),
            "media": float(self.sld_media.get()),
            "navigation": float(self.sld_navigation.get())
        }
        
        try:
            with open(router.CALIBRATION_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4)
                
            logger_framework.log("Command", f"Saved BCI calibration multipliers: Desktop={config['desktop']}, Media={config['media']}, Navigation={config['navigation']}")
            messagebox.showinfo("Configuration Saved", "Calibration parameters updated successfully.")
        except Exception as e:
            err = f"Failed to save calibration weights: {e}"
            logger_framework.log("Error", err, "ERROR")
            messagebox.showerror("Save Failure", err)

    # 10. BCI SIGNAL FEED TAB
    def create_bci_tab(self, parent):
        lbl_title = tk.Label(parent, text="Mental Command BCI Signal Feed Integration", bg=BG_MAIN, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        lbl_title.pack(anchor="w", pady=(0, 20))
        
        # 1. Control frame card
        ctrl_card = tk.LabelFrame(parent, text=" BCI Feed Controls ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                  font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=15, pady=15)
        ctrl_card.pack(fill="x", pady=(0, 15))
        
        lbl_desc = tk.Label(ctrl_card, text="Simulates or executes commands directly from the 128Hz BCI EEG mental command dataset (35 logs).",
                             bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 9, "italic"))
        lbl_desc.pack(anchor="w", pady=(0, 10))
        
        btn_frame = tk.Frame(ctrl_card, bg=BG_CARD)
        btn_frame.pack(fill="x", pady=5)
        
        self.btn_bci_sim = tk.Button(btn_frame, text="Run BCI Feed (Simulation Mode)", bg=COLOR_PRIMARY, fg="#FFFFFF",
                                      activebackground="#2563EB", activeforeground="#FFFFFF",
                                      font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", padx=15, pady=8,
                                      command=lambda: self.run_bci_feed_thread(simulation_mode=True))
        self.btn_bci_sim.pack(side="left", padx=(0, 10))
        
        self.btn_bci_real = tk.Button(btn_frame, text="Run BCI Feed (REAL EXECUTION)", bg=COLOR_ERROR, fg="#FFFFFF",
                                       activebackground="#DC2626", activeforeground="#FFFFFF",
                                       font=("Segoe UI", 10, "bold"), borderwidth=0, cursor="hand2", padx=15, pady=8,
                                       command=lambda: self.run_bci_feed_thread(simulation_mode=False))
        self.btn_bci_real.pack(side="left")
        
        # Progressbar
        pbar_frame = tk.Frame(ctrl_card, bg=BG_CARD)
        pbar_frame.pack(fill="x", pady=(10, 0))
        
        self.lbl_bci_progress = tk.Label(pbar_frame, text="Progress: Ready", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 9, "bold"))
        self.lbl_bci_progress.pack(anchor="w", pady=(0, 5))
        
        self.bci_pbar = ttk.Progressbar(pbar_frame, orient="horizontal", style="TProgressbar", mode="determinate")
        self.bci_pbar.pack(fill="x")
        
        # 2. Stats row grid
        stats_frame = tk.Frame(parent, bg=BG_MAIN)
        stats_frame.pack(fill="x", pady=(0, 15))
        
        # Define 5 columns
        stats_frame.grid_columnconfigure(0, weight=1, uniform="group2")
        stats_frame.grid_columnconfigure(1, weight=1, uniform="group2")
        stats_frame.grid_columnconfigure(2, weight=1, uniform="group2")
        stats_frame.grid_columnconfigure(3, weight=1, uniform="group2")
        stats_frame.grid_columnconfigure(4, weight=1, uniform="group2")
        
        # Stats Cards
        c1 = tk.Frame(stats_frame, bg=BG_CARD, bd=1, relief="solid")
        c1.grid(row=0, column=0, padx=5, sticky="nsew")
        tk.Label(c1, text="TOTAL SIGNALS", bg=BG_CARD, fg=COLOR_MUTED, font=("Segoe UI", 8, "bold")).pack(pady=(10, 2))
        self.lbl_bci_total = tk.Label(c1, text="35", bg=BG_CARD, fg=COLOR_TEXT, font=("Segoe UI", 18, "bold"))
        self.lbl_bci_total.pack(pady=(0, 10))
        
        c2 = tk.Frame(stats_frame, bg=BG_CARD, bd=1, relief="solid")
        c2.grid(row=0, column=1, padx=5, sticky="nsew")
        tk.Label(c2, text="ROUTED & PROCESSED", bg=BG_CARD, fg=COLOR_PRIMARY, font=("Segoe UI", 8, "bold")).pack(pady=(10, 2))
        self.lbl_bci_routed = tk.Label(c2, text="0", bg=BG_CARD, fg=COLOR_PRIMARY, font=("Segoe UI", 18, "bold"))
        self.lbl_bci_routed.pack(pady=(0, 10))
        
        c3 = tk.Frame(stats_frame, bg=BG_CARD, bd=1, relief="solid")
        c3.grid(row=0, column=2, padx=5, sticky="nsew")
        tk.Label(c3, text="SUCCESS (ACTIONS)", bg=BG_CARD, fg=COLOR_SUCCESS, font=("Segoe UI", 8, "bold")).pack(pady=(10, 2))
        self.lbl_bci_success = tk.Label(c3, text="0", bg=BG_CARD, fg=COLOR_SUCCESS, font=("Segoe UI", 18, "bold"))
        self.lbl_bci_success.pack(pady=(0, 10))
        
        c4 = tk.Frame(stats_frame, bg=BG_CARD, bd=1, relief="solid")
        c4.grid(row=0, column=3, padx=5, sticky="nsew")
        tk.Label(c4, text="SKIPPED / REJECTED", bg=BG_CARD, fg=COLOR_WARNING, font=("Segoe UI", 8, "bold")).pack(pady=(10, 2))
        self.lbl_bci_ignored = tk.Label(c4, text="0", bg=BG_CARD, fg=COLOR_WARNING, font=("Segoe UI", 18, "bold"))
        self.lbl_bci_ignored.pack(pady=(0, 10))
        
        c5 = tk.Frame(stats_frame, bg=BG_CARD, bd=1, relief="solid")
        c5.grid(row=0, column=4, padx=5, sticky="nsew")
        tk.Label(c5, text="AVG LATENCY", bg=BG_CARD, fg=COLOR_ERROR, font=("Segoe UI", 8, "bold")).pack(pady=(10, 2))
        self.lbl_bci_latency = tk.Label(c5, text="0.0 ms", bg=BG_CARD, fg=COLOR_ERROR, font=("Segoe UI", 18, "bold"))
        self.lbl_bci_latency.pack(pady=(0, 10))
        
        # 3. Treeview table frame
        table_card = tk.LabelFrame(parent, text=" BCI EEG Mentals dataset (128Hz sample) ", bg=BG_CARD, fg=COLOR_PRIMARY,
                                    font=("Segoe UI", 10, "bold"), bd=1, relief="solid", padx=10, pady=10)
        table_card.pack(fill="both", expand=True)
        
        # Table Columns
        cols = ("timestamp", "bci_cmd", "confidence", "actionable", "mapped", "status", "latency", "details")
        self.bci_tree = ttk.Treeview(table_card, columns=cols, show="headings", style="Treeview")
        
        self.bci_tree.heading("timestamp", text="Timestamp (s)")
        self.bci_tree.heading("bci_cmd", text="BCI Mental State")
        self.bci_tree.heading("confidence", text="Confidence")
        self.bci_tree.heading("actionable", text="Actionable")
        self.bci_tree.heading("mapped", text="Mapped Command")
        self.bci_tree.heading("status", text="Routing Status")
        self.bci_tree.heading("latency", text="Latency")
        self.bci_tree.heading("details", text="Result Details / Reject Reason")
        
        self.bci_tree.column("timestamp", width=90, anchor="center")
        self.bci_tree.column("bci_cmd", width=110, anchor="center")
        self.bci_tree.column("confidence", width=80, anchor="center")
        self.bci_tree.column("actionable", width=80, anchor="center")
        self.bci_tree.column("mapped", width=160, anchor="w")
        self.bci_tree.column("status", width=110, anchor="center")
        self.bci_tree.column("latency", width=80, anchor="center")
        self.bci_tree.column("details", width=250, anchor="w")
        
        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.bci_tree.yview)
        self.bci_tree.configure(yscrollcommand=scrollbar.set)
        
        self.bci_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Populate table
        self.refresh_bci_table()

    def refresh_bci_table(self):
        # Clear treeview
        for item in self.bci_tree.get_children():
            self.bci_tree.delete(item)
        
        # Load signals
        signals = bci_signal_processor.load_bci_signals()
        for idx, sig in enumerate(signals):
            ts = sig.get("Timestamp", 0.0)
            cmd = sig.get("Command", "")
            conf = sig.get("Confidence_Score", 0.0)
            act = str(sig.get("Is_Actionable", False))
            
            # Map command for description statically to avoid rotating indices
            mapping = bci_signal_processor.BCI_COMMAND_MAP.get(cmd)
            if mapping:
                if cmd == "Lift":
                    mapped_cmd = "open [rotate app]"
                elif cmd == "Drop":
                    mapped_cmd = "open [rotate app]"
                else:
                    mapped_cmd = mapping["text"]
            else:
                mapped_cmd = "N/A"
            
            self.bci_tree.insert("", "end", iid=str(idx), values=(
                f"{ts:.4f}",
                cmd,
                f"{conf:.3f}",
                act,
                mapped_cmd,
                "PENDING",
                "0.0 ms",
                "Waiting to run feed..."
            ))

    def run_bci_feed_thread(self, simulation_mode):
        # Reset counters in bci_signal_processor to start rotation from index 0
        bci_signal_processor._lift_idx = 0
        bci_signal_processor._drop_idx = 0
        
        # Disable buttons
        self.btn_bci_sim.config(state="disabled")
        self.btn_bci_real.config(state="disabled")
        
        # Reset progress bar
        self.bci_pbar.config(value=0, maximum=35)
        self.lbl_bci_progress.config(text="Progress: Initializing...")
        
        # Clear stats labels
        self.lbl_bci_routed.config(text="0", fg=COLOR_PRIMARY)
        self.lbl_bci_success.config(text="0", fg=COLOR_SUCCESS)
        self.lbl_bci_ignored.config(text="0", fg=COLOR_WARNING)
        self.lbl_bci_latency.config(text="0.0 ms", fg=COLOR_ERROR)
        
        # Refresh the treeview rows status to "PENDING"
        self.refresh_bci_table()
        
        # Initialize stats container
        self._bci_run_stats = {
            "routed": 0,
            "success": 0,
            "ignored": 0,
            "latencies": []
        }
        
        # Run in thread
        def run():
            try:
                bci_signal_processor.run_full_bci_feed(
                    simulation_mode=simulation_mode,
                    on_progress=self.on_bci_progress
                )
            except Exception as e:
                logger_framework.log("Error", f"BCI feed execution failed: {e}", "ERROR")
                self.after(0, lambda: messagebox.showerror("Execution Error", f"BCI feed failed: {e}"))
                self.after(0, lambda: self.btn_bci_sim.config(state="normal"))
                self.after(0, lambda: self.btn_bci_real.config(state="normal"))
                
        threading.Thread(target=run, daemon=True).start()

    def on_bci_progress(self, index, total, result):
        # Dispatch to main GUI thread
        self.after(0, lambda: self.update_bci_progress_gui(index, total, result))

    def update_bci_progress_gui(self, index, total, result):
        # Update progress bar
        self.bci_pbar.config(value=index)
        pct = int((index / total) * 100)
        self.lbl_bci_progress.config(text=f"Progress: Processing signal {index}/{total} ({pct}%)")
        
        # Update row in treeview
        row_id = str(index - 1)
        if self.bci_tree.exists(row_id):
            status = result.get("status", "SKIPPED")
            latency = result.get("latency_ms", 0.0)
            reason = result.get("reason", "")
            mapped_text = result.get("routed_text", "N/A")
            
            # Formatting latency
            lat_str = f"{latency:.2f} ms" if latency > 0 else "0.0 ms"
            
            # Formatting details
            if status == "SUCCESS":
                details = f"Success! {result.get('action', '')}"
            elif status == "FAILED":
                details = f"Failed routing. {reason}"
            elif status == "COOLDOWN":
                details = "Blocked by duplicate cooldown"
            elif status == "NON-ACTIONABLE":
                details = "Ignored (Is_Actionable=false)"
            elif status == "LOW-CONFIDENCE":
                details = f"Rejected (Conf {result.get('confidence', 0.0):.3f} < 0.70)"
            else:
                details = reason if reason else "Skipped"
                
            self.bci_tree.item(row_id, values=(
                f"{result.get('timestamp', 0.0):.4f}",
                result.get("bci_command", ""),
                f"{result.get('confidence', 0.0):.3f}",
                "True" if status not in ("NON-ACTIONABLE", "SKIPPED") else "False",
                mapped_text,
                status,
                lat_str,
                details
            ))
            
            # Select/Highlight the currently processing row and scroll to it
            self.bci_tree.selection_set(row_id)
            self.bci_tree.see(row_id)
            
        # Update Stats labels dynamically
        status = result.get("status", "SKIPPED")
        latency = result.get("latency_ms", 0.0)
        
        if status == "SUCCESS":
            self._bci_run_stats["success"] += 1
            self._bci_run_stats["routed"] += 1
        elif status in ("FAILED", "COOLDOWN"):
            self._bci_run_stats["routed"] += 1
        elif status in ("NON-ACTIONABLE", "LOW-CONFIDENCE"):
            self._bci_run_stats["ignored"] += 1
            
        if latency > 0:
            self._bci_run_stats["latencies"].append(latency)
            
        # Update stats displays
        self.lbl_bci_routed.config(text=str(self._bci_run_stats["routed"]))
        self.lbl_bci_success.config(text=str(self._bci_run_stats["success"]))
        self.lbl_bci_ignored.config(text=str(self._bci_run_stats["ignored"]))
        
        avg_lat = sum(self._bci_run_stats["latencies"]) / len(self._bci_run_stats["latencies"]) if self._bci_run_stats["latencies"] else 0.0
        self.lbl_bci_latency.config(text=f"{avg_lat:.2f} ms")
        
        # Check if complete
        if index == total:
            # Re-enable buttons
            self.btn_bci_sim.config(state="normal")
            self.btn_bci_real.config(state="normal")
            self.lbl_bci_progress.config(text=f"Progress: Finished processing all {total} signals.")
            
            # Show summary popup
            msg = (f"BCI Signal Feed processing complete!\n\n"
                   f"Total Signals: {total}\n"
                   f"Routed to Pipeline: {self._bci_run_stats['routed']}\n"
                   f"Success actions triggered: {self._bci_run_stats['success']}\n"
                   f"Rejected/Ignored signals: {self._bci_run_stats['ignored']}\n"
                   f"Average Routing Latency: {avg_lat:.2f} ms\n\n"
                   f"Report saved to reports/bci_feed_report.json")
            messagebox.showinfo("BCI Feed Complete", msg)
            
            # Refresh Analytics table to sync the routed commands
            self.refresh_analytics_table()
            
            # Clean up temp stats container
            del self._bci_run_stats

    # --- UPTIME DISPLAY UPDATE ---
    def update_uptime_tick(self):
        elapsed = int(time.time() - self.uptime_start)
        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60
        
        uptime_str = f"Uptime: {hours:02d}:{minutes:02d}:{seconds:02d}"
        self.lbl_uptime.config(text=uptime_str)
        
        self.after(1000, self.update_uptime_tick)

    # Overwrite window close callback to stop background threads cleanly
    def destroy(self):
        # Stop background log daemon
        logger_framework.stop_logger()
        super().destroy()

if __name__ == "__main__":
    app = SynaptiMeshDashboard()
    
    # Simple window focus helper to ensure GUI is brought to foreground
    app.lift()
    app.attributes('-topmost', True)
    app.after(500, lambda: app.attributes('-topmost', False))
    
    app.mainloop()
