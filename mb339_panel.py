import tkinter as tk
import math

try:
    from SimConnect import SimConnect, AircraftRequests, AircraftEvents
    SIMCONNECT_AVAILABLE = True
except ImportError:
    SIMCONNECT_AVAILABLE = False


class MB339SecondaryPanel:
    def __init__(self, root):
        self.root = root
        self.root.title("Aermacchi MB-339 — Ultrawide 1920x720 Companion Panel")
        self.root.geometry("1920x720")
        self.root.configure(bg="#14181d")
        self.root.attributes("-topmost", False)

        self.sm = None
        self.aq = None
        self.ae = None
        self.connected = False
        self.is_paused = False

        self.LBS_PER_GAL = 6.7

        self.data = {
            "ap_master": 0,
            "fd_active": 0,
            "hdg_lock": 0,
            "nav_lock": 0,
            "alt_lock": 0,
            "gps_drives_nav1": 0,
            "heading": 0.0,
            "hdg_bug": 0.0,
            "crs": 0.0,
            "alt": 0.0,
            "ias": 0.0,
            "gs": 0.0,
            "vs": 0.0,
            "wp_id": "N/A",
            "wp_dist": 0.0,
            "wp_ete": 0.0,
            "rpm": 0.0,
            "egt": 0.0,
            "fuel_flow_pph": 0.0,
            "fuel_total_lbs": 1850.0,
            "fuel_capacity_lbs": 2400.0,
            "tank_center_lbs": 1100.0,
            "tank_center_cap": 1720.0,
            "tank_left_lbs": 375.0,
            "tank_left_cap": 560.0,
            "tank_right_lbs": 375.0,
            "tank_right_cap": 560.0,
        }

        self._build_ui()
        self._connect_sim()
        self._update_loop()

    def _connect_sim(self):
        if not SIMCONNECT_AVAILABLE:
            self.status_lbl.config(text="SIMCONNECT NON INSTALLATA — DEMO MODE", fg="#ff9800")
            return
        try:
            self.sm = SimConnect()
            self.aq = AircraftRequests(self.sm, _time=50)
            self.ae = AircraftEvents(self.sm)
            self.connected = True
            self.status_lbl.config(text="CONNESSO A MSFS 2024 (1920x720)", fg="#4caf50")
        except Exception:
            self.connected = False
            self.status_lbl.config(text="IN ATTESA DI MSFS 2024...", fg="#f44336")

    def _build_ui(self):
        # Barra superiore compatta
        top_bar = tk.Frame(self.root, bg="#0d1014", pady=4, padx=12)
        top_bar.pack(fill=tk.X)

        self.status_lbl = tk.Label(
            top_bar, text="Inizializzazione...", font=("Consolas", 10, "bold"), bg="#0d1014", fg="#aaaaaa"
        )
        self.status_lbl.pack(side=tk.LEFT)

        self.pause_btn = tk.Button(
            top_bar, text="⏸ SOSPENDI", command=self._toggle_pause,
            bg="#b71c1c", fg="#ffffff", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=8, pady=2
        )
        self.pause_btn.pack(side=tk.RIGHT, padx=6)

        self.topmost_var = tk.BooleanVar(value=False)
        top_chk = tk.Checkbutton(
            top_bar, text="In primo piano", variable=self.topmost_var, command=self._toggle_topmost,
            bg="#0d1014", fg="#cccccc", selectcolor="#1e242b", activebackground="#0d1014", font=("Segoe UI", 9)
        )
        top_chk.pack(side=tk.RIGHT, padx=8)

        recon_btn = tk.Button(
            top_bar, text="Riconnetti", command=self._connect_sim,
            bg="#263238", fg="#ffffff", font=("Segoe UI", 9, "bold"), relief=tk.FLAT, padx=8, pady=2
        )
        recon_btn.pack(side=tk.RIGHT)

        # Layout principale basato su GRID rigorosa al 50% / 50%
        main_frame = tk.Frame(self.root, bg="#14181d", padx=8, pady=6)
        main_frame.pack(fill=tk.BOTH, expand=True)

        main_frame.grid_columnconfigure(0, weight=1, uniform="half")
        main_frame.grid_columnconfigure(1, weight=1, uniform="half")
        main_frame.grid_rowconfigure(0, weight=1)

        # =========================================================================
        # COLONNA DI SINISTRA (50% larghezza)
        # =========================================================================
        left_col = tk.Frame(main_frame, bg="#14181d")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 4))

        # Riga superiore sinistra: RDU + HSI affiancati e ingranditi
        top_left_row = tk.Frame(left_col, bg="#14181d")
        top_left_row.pack(fill=tk.X, pady=(0, 4))

        # 1. RDU & Dati Volo Ingranditi
        col1 = tk.Frame(top_left_row, bg="#1c2229", bd=1, relief=tk.SOLID, padx=8, pady=6)
        col1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 3))

        tk.Label(col1, text="RDU & DATI VOLO", font=("Segoe UI", 10, "bold"), bg="#1c2229", fg="#90caf9").pack(anchor="w", pady=(0, 4))

        rdu_frame = tk.Frame(col1, bg="#0a190a", bd=2, relief=tk.SUNKEN, padx=8, pady=6)
        rdu_frame.pack(fill=tk.X, pady=(0, 6))

        self.rdu_wp_lbl = tk.Label(rdu_frame, text="WPT: ---", font=("Consolas", 14, "bold"), bg="#0a190a", fg="#00e676", anchor="w")
        self.rdu_wp_lbl.pack(fill=tk.X)
        self.rdu_dist_lbl = tk.Label(rdu_frame, text="DIS:  0.0 NM", font=("Consolas", 14, "bold"), bg="#0a190a", fg="#00e676", anchor="w")
        self.rdu_dist_lbl.pack(fill=tk.X)
        self.rdu_ete_lbl = tk.Label(rdu_frame, text="TTG: 00:00", font=("Consolas", 14, "bold"), bg="#0a190a", fg="#00e676", anchor="w")
        self.rdu_ete_lbl.pack(fill=tk.X)
        self.rdu_gs_lbl = tk.Label(rdu_frame, text="GS :   0 KT", font=("Consolas", 14, "bold"), bg="#0a190a", fg="#00e676", anchor="w")
        self.rdu_gs_lbl.pack(fill=tk.X)

        self.ias_lbl = self._create_metric_row(col1, "IAS:", "0 KT", font_size=12)
        self.alt_lbl = self._create_metric_row(col1, "ALT:", "0 FT", font_size=12)
        self.vs_lbl = self._create_metric_row(col1, "V/S:", "0 FPM", font_size=12)

        # 2. HSI Sintetico Ingrandito
        col2 = tk.Frame(top_left_row, bg="#1c2229", bd=1, relief=tk.SOLID, padx=8, pady=6)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(3, 0))

        tk.Label(col2, text="HSI SINTETICO", font=("Segoe UI", 10, "bold"), bg="#1c2229", fg="#90caf9").pack(anchor="w")

        self.hsi_canvas = tk.Canvas(col2, width=220, height=195, bg="#11151a", highlightthickness=0)
        self.hsi_canvas.pack(pady=4)

        hsi_info = tk.Frame(col2, bg="#1c2229")
        hsi_info.pack(fill=tk.X, pady=2)
        self.hdg_val_lbl = tk.Label(hsi_info, text="HDG:0°", font=("Consolas", 10, "bold"), bg="#1c2229", fg="#ffffff")
        self.hdg_val_lbl.pack(side=tk.LEFT, expand=True)
        self.bug_val_lbl = tk.Label(hsi_info, text="BUG:0°", font=("Consolas", 10, "bold"), bg="#1c2229", fg="#ffab00")
        self.bug_val_lbl.pack(side=tk.LEFT, expand=True)
        self.crs_val_lbl = tk.Label(hsi_info, text="CRS:0°", font=("Consolas", 10, "bold"), bg="#1c2229", fg="#e040fb")
        self.crs_val_lbl.pack(side=tk.LEFT, expand=True)

        adj_frame = tk.Frame(col2, bg="#1c2229")
        adj_frame.pack(fill=tk.X, pady=4)
        tk.Button(adj_frame, text="BUG -1°", command=lambda: self._trigger_event("HEADING_BUG_DEC"), bg="#263238", fg="white", relief=tk.FLAT, font=("Segoe UI", 9), width=6).pack(side=tk.LEFT, padx=1, expand=True)
        tk.Button(adj_frame, text="SYNC", command=self._sync_hdg_bug, bg="#37474f", fg="#ffab00", relief=tk.FLAT, font=("Segoe UI", 9, "bold"), width=6).pack(side=tk.LEFT, padx=1, expand=True)
        tk.Button(adj_frame, text="BUG +1°", command=lambda: self._trigger_event("HEADING_BUG_INC"), bg="#263238", fg="white", relief=tk.FLAT, font=("Segoe UI", 9), width=6).pack(side=tk.LEFT, padx=1, expand=True)

        # 3. Autopilota & FD in basso a sinistra
        col3 = tk.Frame(left_col, bg="#1c2229", bd=1, relief=tk.SOLID, padx=10, pady=8)
        col3.pack(fill=tk.X)

        tk.Label(col3, text="AUTOPILOTA & FLIGHT DIRECTOR", font=("Segoe UI", 10, "bold"), bg="#1c2229", fg="#90caf9").pack(anchor="w", pady=(0, 6))

        ap_buttons_grid = tk.Frame(col3, bg="#1c2229")
        ap_buttons_grid.pack(fill=tk.X)

        ap_col_l = tk.Frame(ap_buttons_grid, bg="#1c2229")
        ap_col_l.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        ap_col_r = tk.Frame(ap_buttons_grid, bg="#1c2229")
        ap_col_r.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        self.btn_ap = self._create_ap_button(ap_col_l, "AP MASTER", lambda: self._trigger_event("AP_MASTER"))
        self.btn_fd = self._create_ap_button(ap_col_l, "FLIGHT DIRECTOR", lambda: self._trigger_event("TOGGLE_FLIGHT_DIRECTOR"))
        self.btn_rnav = self._create_ap_button(ap_col_l, "SORGENTE: RNAV", lambda: self._trigger_event("TOGGLE_GPS_DRIVES_NA1"))

        self.btn_hdg = self._create_ap_button(ap_col_r, "MODO HDG", lambda: self._trigger_event("AP_HDG_HOLD"))
        self.btn_nav = self._create_ap_button(ap_col_r, "MODO NAV", lambda: self._trigger_event("AP_NAV1_HOLD"))
        self.btn_alt = self._create_ap_button(ap_col_r, "MODO ALT", lambda: self._trigger_event("AP_ALT_HOLD"))

        macro_btn = tk.Button(
            col3, text="MACRO CROCIERA (Attiva Tutto)", command=self._engage_cruise_macro,
            bg="#1b5e20", fg="#ffffff", activebackground="#2e7d32", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=6
        )
        macro_btn.pack(fill=tk.X, pady=(8, 0))

        # =========================================================================
        # COLONNA DI DESTRA (50% larghezza) - MOTORE & CARBURANTE
        # =========================================================================
        col4 = tk.Frame(main_frame, bg="#1c2229", bd=1, relief=tk.SOLID, padx=14, pady=10)
        col4.grid(row=0, column=1, sticky="nsew", padx=(4, 0))

        tk.Label(col4, text="MOTORE VIPER & GESTIONE CARBURANTE", font=("Segoe UI", 12, "bold"), bg="#1c2229", fg="#ffb74d").pack(anchor="w", pady=(0, 10))

        self.rpm_lbl = self._create_metric_row(col4, "N1 / RPM Motore:", "0.0 %", font_size=13)
        self.egt_lbl = self._create_metric_row(col4, "EGT (Temperatura scarico):", "0 °C", font_size=13)
        self.ff_lbl = self._create_metric_row(col4, "Fuel Flow (Consumo istantaneo):", "0 LBS/H", font_size=13)

        tk.Frame(col4, bg="#37474f", height=2).pack(fill=tk.X, pady=14)

        fuel_info_frame = tk.Frame(col4, bg="#1c2229")
        fuel_info_frame.pack(fill=tk.X, pady=(0, 10))

        self.endurance_lbl = tk.Label(fuel_info_frame, text="AUTONOMIA STIMATA: --:-- | TOT: 0 LBS", font=("Consolas", 11, "bold"), bg="#1c2229", fg="#ffffff")
        self.endurance_lbl.pack(side=tk.LEFT)

        self.transf_warn_lbl = tk.Label(fuel_info_frame, text="TRAVASO: OK", font=("Consolas", 11, "bold"), bg="#1c2229", fg="#4caf50")
        self.transf_warn_lbl.pack(side=tk.RIGHT)

        tanks_box = tk.Frame(col4, bg="#1c2229")
        tanks_box.pack(fill=tk.BOTH, expand=True, pady=4)

        self.tank_left_ui = self._create_tank_widget(tanks_box, "ALA L")
        self.tank_center_ui = self._create_tank_widget(tanks_box, "FUSOLIERA")
        self.tank_right_ui = self._create_tank_widget(tanks_box, "ALA R")

    def _toggle_pause(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.config(text="▶ RIPRENDI", bg="#2e7d32")
            self.status_lbl.config(text="IN PAUSA", fg="#ffab00")
        else:
            self.pause_btn.config(text="⏸ SOSPENDI", bg="#b71c1c")
            self.status_lbl.config(text="CONNESSO A MSFS 2024" if self.connected else "IN ATTESA...", fg="#4caf50" if self.connected else "#f44336")

    def _create_tank_widget(self, parent, title):
        box = tk.Frame(parent, bg="#14181d", bd=1, relief=tk.SOLID, padx=6, pady=6)
        box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        top = tk.Frame(box, bg="#14181d")
        top.pack(fill=tk.X)
        tk.Label(top, text=title, font=("Segoe UI", 9, "bold"), bg="#14181d", fg="#b0bec5").pack(side=tk.LEFT)
        val_lbl = tk.Label(top, text="0 LBS", font=("Consolas", 9, "bold"), bg="#14181d", fg="#ffffff")
        val_lbl.pack(side=tk.RIGHT)
        bar_canvas = tk.Canvas(box, height=24, bg="#0d1014", highlightthickness=0)
        bar_canvas.pack(fill=tk.X, pady=(6, 0))
        return {"canvas": bar_canvas, "label": val_lbl}

    def _update_tank_widget(self, widget, current_lbs, capacity_lbs):
        cap = max(capacity_lbs, 1.0)
        pct = max(0.0, min(100.0, (current_lbs / cap) * 100.0))
        widget["label"].config(text=f"{int(current_lbs)}L ({int(pct)}%)")
        c = widget["canvas"]
        c.delete("all")
        w = max(c.winfo_width(), 95)
        h = 24
        fill_w = int((pct / 100.0) * w)
        color = "#00e676" if pct > 40 else ("#ffab00" if pct > 20 else "#f44336")
        if fill_w > 0:
            c.create_rectangle(0, 0, fill_w, h, fill=color, width=0)

    def _create_metric_row(self, parent, label_text, default_val, font_size=12):
        row = tk.Frame(parent, bg="#1c2229", pady=6)
        row.pack(fill=tk.X)
        tk.Label(row, text=label_text, font=("Segoe UI", font_size), bg="#1c2229", fg="#b0bec5").pack(side=tk.LEFT)
        val_lbl = tk.Label(row, text=default_val, font=("Consolas", font_size + 2, "bold"), bg="#1c2229", fg="#ffffff")
        val_lbl.pack(side=tk.RIGHT)
        return val_lbl

    def _create_ap_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, command=command, bg="#263238", fg="#90a4ae", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=6)
        btn.pack(fill=tk.X, pady=3)
        return btn

    def _toggle_topmost(self):
        self.root.attributes("-topmost", self.topmost_var.get())

    def _trigger_event(self, event_name):
        if self.connected and self.ae:
            try:
                ev = self.ae.find(event_name)
                if ev: ev()
            except Exception:
                pass
        else:
            toggle_map = {"AP_MASTER": "ap_master", "TOGGLE_FLIGHT_DIRECTOR": "fd_active", "TOGGLE_GPS_DRIVES_NA1": "gps_drives_nav1", "AP_HDG_HOLD": "hdg_lock", "AP_NAV1_HOLD": "nav_lock", "AP_ALT_HOLD": "alt_lock"}
            if event_name in toggle_map:
                k = toggle_map[event_name]
                self.data[k] = 0 if self.data[k] else 1
            elif event_name == "HEADING_BUG_INC":
                self.data["hdg_bug"] = (self.data["hdg_bug"] + 1) % 360
            elif event_name == "HEADING_BUG_DEC":
                self.data["hdg_bug"] = (self.data["hdg_bug"] - 1) % 360

    def _sync_hdg_bug(self):
        if self.connected and self.aq:
            try:
                self.aq.set("AUTOPILOT_HEADING_LOCK_DIR", round(self.data["heading"]))
            except Exception:
                pass
        else:
            self.data["hdg_bug"] = round(self.data["heading"])

    def _engage_cruise_macro(self):
        if not self.data["gps_drives_nav1"]: self._trigger_event("TOGGLE_GPS_DRIVES_NA1")
        if not self.data["fd_active"]: self._trigger_event("TOGGLE_FLIGHT_DIRECTOR")
        if not self.data["nav_lock"]: self._trigger_event("AP_NAV1_HOLD")
        if not self.data["alt_lock"]: self._trigger_event("AP_ALT_HOLD")
        if not self.data["ap_master"]: self._trigger_event("AP_MASTER")

    def _read_sim_data(self):
        if not self.connected or not self.aq:
            return
        try:
            def safe_get(var_name, default=0.0):
                val = self.aq.get(var_name)
                return val if val is not None else default

            self.data["ap_master"] = int(safe_get("AUTOPILOT_MASTER", 0))
            self.data["fd_active"] = int(safe_get("AUTOPILOT_FLIGHT_DIRECTOR_ACTIVE", 0))
            self.data["hdg_lock"] = int(safe_get("AUTOPILOT_HEADING_LOCK", 0))
            self.data["nav_lock"] = int(safe_get("AUTOPILOT_NAV1_LOCK", 0))
            self.data["alt_lock"] = int(safe_get("AUTOPILOT_ALTITUDE_LOCK", 0))
            self.data["gps_drives_nav1"] = int(safe_get("GPS_DRIVES_NAV1", 0))

            self.data["heading"] = float(safe_get("PLANE_HEADING_DEGREES_GYRO", 0.0))
            self.data["hdg_bug"] = float(safe_get("AUTOPILOT_HEADING_LOCK_DIR", 0.0))
            self.data["crs"] = float(safe_get("NAV_OBS:1", 0.0))

            self.data["alt"] = float(safe_get("INDICATED_ALTITUDE", 0.0))
            self.data["ias"] = float(safe_get("AIRSPEED_INDICATED", 0.0))
            self.data["gs"] = float(safe_get("GPS_GROUND_SPEED", 0.0)) * 1.94384
            self.data["vs"] = float(safe_get("VERTICAL_SPEED", 0.0))

            wp_ident = self.aq.get("GPS_WP_NEXT_ID")
            if isinstance(wp_ident, bytes):
                wp_ident = wp_ident.decode("utf-8", errors="ignore").strip("\x00")
            self.data["wp_id"] = str(wp_ident) if wp_ident else "---"

            self.data["wp_dist"] = float(safe_get("GPS_WP_DISTANCE", 0.0)) / 1852.0
            self.data["wp_ete"] = float(safe_get("GPS_WP_ETE", 0.0))

            self.data["rpm"] = float(safe_get("TURB_ENG_N1:1", 0.0))
            rankine = float(safe_get("TURB_ENG_ITT:1", 491.67))
            self.data["egt"] = (rankine - 491.67) * 5.0 / 9.0 if rankine > 200 else 0.0
            self.data["fuel_flow_pph"] = float(safe_get("ENG_FUEL_FLOW_PPH:1", 0.0))

            fuel_gal = float(safe_get("FUEL_TOTAL_QUANTITY", 0.0))
            cap_gal = float(safe_get("FUEL_TOTAL_CAPACITY", 1.0))
            self.data["fuel_total_lbs"] = fuel_gal * self.LBS_PER_GAL
            self.data["fuel_capacity_lbs"] = max(cap_gal * self.LBS_PER_GAL, 1.0)

            c_gal = float(safe_get("FUEL_TANK_CENTER_QUANTITY", 0.0))
            c_cap = float(safe_get("FUEL_TANK_CENTER_CAPACITY", 0.0))
            self.data["tank_center_lbs"] = c_gal * self.LBS_PER_GAL
            self.data["tank_center_cap"] = max(c_cap * self.LBS_PER_GAL, 1.0)

            l_gal = float(safe_get("FUEL_TANK_LEFT_MAIN_QUANTITY", 0.0)) + float(safe_get("FUEL_TANK_LEFT_AUX_QUANTITY", 0.0)) + float(safe_get("FUEL_TANK_LEFT_TIP_QUANTITY", 0.0))
            l_cap = float(safe_get("FUEL_TANK_LEFT_MAIN_CAPACITY", 0.0)) + float(safe_get("FUEL_TANK_LEFT_AUX_CAPACITY", 0.0)) + float(safe_get("FUEL_TANK_LEFT_TIP_CAPACITY", 0.0))
            self.data["tank_left_lbs"] = l_gal * self.LBS_PER_GAL
            self.data["tank_left_cap"] = max(l_cap * self.LBS_PER_GAL, 1.0)

            r_gal = float(safe_get("FUEL_TANK_RIGHT_MAIN_QUANTITY", 0.0)) + float(safe_get("FUEL_TANK_RIGHT_AUX_QUANTITY", 0.0)) + float(safe_get("FUEL_TANK_RIGHT_TIP_QUANTITY", 0.0))
            r_cap = float(safe_get("FUEL_TANK_RIGHT_MAIN_CAPACITY", 0.0)) + float(safe_get("FUEL_TANK_RIGHT_AUX_CAPACITY", 0.0)) + float(safe_get("FUEL_TANK_RIGHT_TIP_CAPACITY", 0.0))
            self.data["tank_right_lbs"] = r_gal * self.LBS_PER_GAL
            self.data["tank_right_cap"] = max(r_cap * self.LBS_PER_GAL, 1.0)
        except Exception:
            pass

    def _draw_hsi(self):
        c = self.hsi_canvas
        c.delete("all")
        cx, cy, r = 105, 95, 78
        c.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#455a64", width=2, fill="#0d1117")
        hdg = self.data["heading"]

        for deg in range(0, 360, 30):
            rel_angle = math.radians(deg - hdg - 90)
            x1 = cx + (r - 9) * math.cos(rel_angle)
            y1 = cy + (r - 9) * math.sin(rel_angle)
            x2 = cx + r * math.cos(rel_angle)
            y2 = cy + r * math.sin(rel_angle)
            c.create_line(x1, y1, x2, y2, fill="#90a4ae", width=2)
            label_map = {0: "N", 90: "E", 180: "S", 270: "W"}
            txt = label_map.get(deg, str(deg // 10))
            tx = cx + (r - 20) * math.cos(rel_angle)
            ty = cy + (r - 20) * math.sin(rel_angle)
            c.create_text(tx, ty, text=txt, fill="#cfd8dc", font=("Consolas", 10, "bold"))

        crs_rel = math.radians(self.data["crs"] - hdg - 90)
        cx1 = cx + (r - 14) * math.cos(crs_rel)
        cy1 = cy + (r - 14) * math.sin(crs_rel)
        cx2 = cx - (r - 14) * math.cos(crs_rel)
        cy2 = cy - (r - 14) * math.sin(crs_rel)
        c.create_line(cx2, cy2, cx1, cy1, fill="#e040fb", width=2, arrow=tk.LAST)

        bug_rel = math.radians(self.data["hdg_bug"] - hdg - 90)
        bx = cx + r * math.cos(bug_rel)
        by = cy + r * math.sin(bug_rel)
        c.create_oval(bx - 5, by - 5, bx + 5, by + 5, fill="#ffab00", outline="#000000")

        c.create_polygon(cx, 15, cx - 5, 5, cx + 5, 5, fill="#ffab00")
        c.create_line(cx, cy - 9, cx, cy + 9, fill="#ffffff", width=2)
        c.create_line(cx - 9, cy, cx + 9, cy, fill="#ffffff", width=2)

    def _update_button_style(self, btn, active, active_bg="#00c853", active_fg="#000000"):
        if active:
            btn.config(bg=active_bg, fg=active_fg)
        else:
            btn.config(bg="#263238", fg="#90a4ae")

    def _update_loop(self):
        if not self.is_paused:
            self._read_sim_data()

            ete_sec = int(self.data["wp_ete"])
            ete_m, ete_s = divmod(ete_sec, 60)
            ete_h, ete_m = divmod(ete_m, 60)
            ete_str = f"{ete_h:02d}:{ete_m:02d}" if ete_h > 0 else f"{ete_m:02d}:{ete_s:02d}"

            self.rdu_wp_lbl.config(text=f"WPT: {self.data['wp_id']}")
            self.rdu_dist_lbl.config(text=f"DIS: {self.data['wp_dist']:5.1f} NM")
            self.rdu_ete_lbl.config(text=f"TTG: {ete_str}")
            self.rdu_gs_lbl.config(text=f"GS : {int(self.data['gs']):3d} KT")

            self.ias_lbl.config(text=f"{int(self.data['ias'])} KT")
            self.alt_lbl.config(text=f"{int(self.data['alt'])} FT")
            self.vs_lbl.config(text=f"{int(self.data['vs']):+d} FPM")

            self.rpm_lbl.config(text=f"{self.data['rpm']:.1f} %")
            self.egt_lbl.config(text=f"{int(self.data['egt'])} °C")
            self.ff_lbl.config(text=f"{int(self.data['fuel_flow_pph'])} LBS/H")

            ff = self.data["fuel_flow_pph"]
            tot_lbs = self.data["fuel_total_lbs"]
            if ff > 50.0:
                hours_left = tot_lbs / ff
                end_h = int(hours_left)
                end_m = int((hours_left - end_h) * 60)
                end_str = f"{end_h:02d}h {end_m:02d}m"
            else:
                end_str = "--:--"

            self.endurance_lbl.config(text=f"AUTONOMIA: {end_str} | TOT: {int(tot_lbs)} LBS")

            self._update_tank_widget(self.tank_left_ui, self.data["tank_left_lbs"], self.data["tank_left_cap"])
            self._update_tank_widget(self.tank_center_ui, self.data["tank_center_lbs"], self.data["tank_center_cap"])
            self._update_tank_widget(self.tank_right_ui, self.data["tank_right_lbs"], self.data["tank_right_cap"])

            center_pct = (self.data["tank_center_lbs"] / max(self.data["tank_center_cap"], 1.0)) * 100.0
            wing_lbs = self.data["tank_left_lbs"] + self.data["tank_right_lbs"]
            imbalance_lbs = abs(self.data["tank_left_lbs"] - self.data["tank_right_lbs"])

            if wing_lbs > 40.0 and center_pct < 65.0:
                self.transf_warn_lbl.config(text="⚠ CHECK FUEL TRANSF", fg="#ff5252")
            elif imbalance_lbs > 80.0:
                self.transf_warn_lbl.config(text=f"⚠ ASIMMETRIA ({int(imbalance_lbs)} LBS)", fg="#ffab00")
            else:
                self.transf_warn_lbl.config(text="TRAVASO: OK", fg="#4caf50")

            self.hdg_val_lbl.config(text=f"HDG:{int(self.data['heading']):03d}°")
            self.bug_val_lbl.config(text=f"BUG:{int(self.data['hdg_bug']):03d}°")
            self.crs_val_lbl.config(text=f"CRS:{int(self.data['crs']):03d}°")

            self._update_button_style(self.btn_ap, self.data["ap_master"], "#00e676", "#000000")
            self._update_button_style(self.btn_fd, self.data["fd_active"], "#ffd600", "#000000")

            if self.data["gps_drives_nav1"]:
                self.btn_rnav.config(text="SORGENTE: RNAV", bg="#00b0ff", fg="#000000")
            else:
                self.btn_rnav.config(text="SORGENTE: VOR/TACAN", bg="#263238", fg="#ffffff")

            self._update_button_style(self.btn_hdg, self.data["hdg_lock"])
            self._update_button_style(self.btn_nav, self.data["nav_lock"])
            self._update_button_style(self.btn_alt, self.data["alt_lock"])

            self._draw_hsi()

        self.root.after(200, self._update_loop)


if __name__ == "__main__":
    root = tk.Tk()
    app = MB339SecondaryPanel(root)
    root.mainloop()