import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser

import customtkinter as ctk
from PIL import (
    Image, ImageDraw, ImageFont, ImageTk,
    ImageColor, ImageOps, ImageFilter
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class FiligranStudio(ctk.CTk):

    APP_NAME = "Filigran Studio"

    BG = "#0B1120"
    PANEL = "#111B2E"
    PANEL2 = "#17243A"
    PANEL3 = "#20314B"
    ACCENT = "#4F8CFF"
    GREEN = "#168A58"
    GREEN_HOVER = "#20A66D"
    TEXT = "#EDF3FF"
    MUTED = "#91A2BD"
    RED = "#B84758"

    FONTS = [
        "Arial", "Verdana", "Times New Roman", "Courier New",
        "Georgia", "Tahoma", "Trebuchet MS", "Impact",
        "Comic Sans MS", "Calibri", "Cambria", "Candara",
        "Consolas", "Segoe UI", "Bahnschrift",
        "Franklin Gothic", "Garamond", "Palatino Linotype",
        "Lucida Console", "Arial Black", "Segoe UI Symbol"
    ]

    FONT_FILES = {
        "Arial": "arial.ttf",
        "Verdana": "verdana.ttf",
        "Times New Roman": "times.ttf",
        "Courier New": "cour.ttf",
        "Georgia": "georgia.ttf",
        "Tahoma": "tahoma.ttf",
        "Trebuchet MS": "trebuc.ttf",
        "Impact": "impact.ttf",
        "Comic Sans MS": "comic.ttf",
        "Calibri": "calibri.ttf",
        "Cambria": "cambria.ttc",
        "Candara": "Candara.ttf",
        "Consolas": "consola.ttf",
        "Segoe UI": "segoeui.ttf",
        "Bahnschrift": "bahnschrift.ttf",
        "Franklin Gothic": "framd.ttf",
        "Garamond": "GARA.TTF",
        "Palatino Linotype": "pala.ttf",
        "Lucida Console": "lucon.ttf",
        "Arial Black": "ariblk.ttf",
        "Segoe UI Symbol": "seguisym.ttf"
    }

    ICON_OPTIONS = [
        "★", "☆", "✓", "✔", "✦", "✧", "◆", "◇",
        "●", "○", "■", "□", "♥", "♡", "⚡", "☀",
        "☾", "☯", "♛", "♕", "✿", "❀", "❖", "➤",
        "➜", "➤", "©", "®", "™", "∞", "＋", "✚",
        "❄", "☁", "☂", "♬", "♪", "⚙", "⌘", "⬡"
    ]

    POSITIONS = [
        "Sol üst", "Üst orta", "Sağ üst",
        "Sol orta", "Orta", "Sağ orta",
        "Sol alt", "Alt orta", "Sağ alt"
    ]

    def __init__(self):
        super().__init__()

        self.title(self.APP_NAME)
        self.geometry("1500x940")
        self.minsize(1150, 760)
        self.configure(fg_color=self.BG)

        self.original = None
        self.source_path = None
        self.result = None
        self.preview_photo = None

        self.layers = []
        self.selected_layer = None
        self.layer_counter = 0

        self.dragging = False
        self.drag_offset = (0, 0)
        self.preview_box = (0, 0, 1, 1)

        self.text_color = "#FFFFFF"
        self.icon_color = "#FFFFFF"
        self.logo_original = None
        self.logo_path = None

        self.show_original = False

        self.build_interface()
        self.bind_shortcuts()
        self.refresh_layers()
        self.set_status("Hazır. Başlamak için bir fotoğraf aç.")

    # =====================================================
    # ARAYÜZ
    # =====================================================

    def build_interface(self):

        header = ctk.CTkFrame(
            self, fg_color=self.PANEL,
            corner_radius=0, height=72
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.pack(side="left", padx=22)

        ctk.CTkLabel(
            brand, text="◆",
            text_color=self.ACCENT,
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            brand, text="Filigran Studio",
            text_color=self.TEXT,
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="PROFESSIONAL WATERMARK WORKSPACE",
            text_color=self.MUTED,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(side="left", padx=28)

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.pack(side="right", padx=18)

        self.make_button(
            actions, "＋ Fotoğraf Aç",
            self.open_image, self.ACCENT
        ).pack(side="left", padx=4)

        self.make_button(
            actions, "▧ Toplu İşlem",
            self.batch_process, self.PANEL2
        ).pack(side="left", padx=4)

        self.make_button(
            actions, "↓ Dışa Aktar",
            self.export_image, self.GREEN
        ).pack(side="left", padx=4)

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=16, pady=15)

        # SOL PANEL

        left = ctk.CTkFrame(
            main, fg_color=self.PANEL,
            corner_radius=15, width=225
        )
        left.pack(side="left", fill="y", padx=(0, 12))
        left.pack_propagate(False)

        ctk.CTkLabel(
            left, text="KATMAN YÖNETİMİ",
            text_color=self.TEXT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=15, pady=(17, 12))

        self.layer_list = ctk.CTkScrollableFrame(
            left, fg_color="transparent"
        )
        self.layer_list.pack(fill="both", expand=True, padx=8)

        self.make_button(
            left, "＋ Yeni Metin",
            self.add_text_layer, self.PANEL2
        ).pack(fill="x", padx=10, pady=4)

        self.make_button(
            left, "＋ Yeni İkon",
            self.add_icon_layer, self.PANEL2
        ).pack(fill="x", padx=10, pady=4)

        self.make_button(
            left, "Katmanı Sil",
            self.delete_layer, self.RED
        ).pack(fill="x", padx=10, pady=(4, 12))

        # ORTA ALAN

        workspace = ctk.CTkFrame(
            main, fg_color=self.PANEL,
            corner_radius=15
        )
        workspace.pack(
            side="left", fill="both",
            expand=True, padx=(0, 12)
        )

        toolbar = ctk.CTkFrame(
            workspace, fg_color="transparent",
            height=50
        )
        toolbar.pack(fill="x", padx=14, pady=8)
        toolbar.pack_propagate(False)

        ctk.CTkLabel(
            toolbar, text="ÇALIŞMA ALANI",
            text_color=self.TEXT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="left")

        self.file_label = ctk.CTkLabel(
            toolbar, text="Fotoğraf seçilmedi",
            text_color=self.MUTED
        )
        self.file_label.pack(side="left", padx=15)

        self.make_button(
            toolbar, "◐ Karşılaştır",
            self.toggle_comparison, self.PANEL2
        ).pack(side="right")

        canvas_frame = ctk.CTkFrame(
            workspace, fg_color="#080E19",
            corner_radius=12
        )
        canvas_frame.pack(
            fill="both", expand=True,
            padx=13, pady=8
        )

        self.canvas = tk.Canvas(
            canvas_frame,
            bg="#080E19",
            highlightthickness=0,
            cursor="crosshair"
        )
        self.canvas.pack(
            fill="both", expand=True,
            padx=8, pady=8
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self.render_preview()
        )
        self.canvas.bind(
            "<ButtonPress-1>", self.start_drag
        )
        self.canvas.bind(
            "<B1-Motion>", self.drag_layer
        )
        self.canvas.bind(
            "<ButtonRelease-1>", self.stop_drag
        )

        status_frame = ctk.CTkFrame(
            workspace, fg_color="transparent",
            height=35
        )
        status_frame.pack(fill="x", padx=15, pady=5)

        self.status_label = ctk.CTkLabel(
            status_frame, text="",
            text_color=self.MUTED,
            font=ctk.CTkFont(size=11)
        )
        self.status_label.pack(side="left")

        self.dimensions_label = ctk.CTkLabel(
            status_frame, text="",
            text_color=self.MUTED
        )
        self.dimensions_label.pack(side="right")

        # SAĞ PANEL

        inspector = ctk.CTkFrame(
            main, fg_color=self.PANEL,
            corner_radius=15, width=360
        )
        inspector.pack(side="right", fill="y")
        inspector.pack_propagate(False)

        ctk.CTkLabel(
            inspector, text="DÜZENLEME PANELİ",
            text_color=self.TEXT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 8))

        self.tabs = ctk.CTkTabview(
            inspector,
            fg_color=self.PANEL2,
            corner_radius=12,
            segmented_button_selected_color=self.ACCENT,
            segmented_button_selected_hover_color="#3978E8"
        )
        self.tabs.pack(
            fill="both", expand=True,
            padx=10, pady=(0, 12)
        )

        for name in [
            "Metin", "Logo", "İkon",
            "Konum", "Efektler", "Dışa Aktar"
        ]:
            self.tabs.add(name)

        self.build_text_tab()
        self.build_logo_tab()
        self.build_icon_tab()
        self.build_position_tab()
        self.build_effects_tab()
        self.build_export_tab()

    # =====================================================
    # GENEL ARAYÜZ YARDIMCILARI
    # =====================================================

    def make_button(
        self, parent, text, command,
        color=None, width=None, height=36
    ):
        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            width=width or 130,
            height=height,
            fg_color=color or self.PANEL2,
            hover_color=self.ACCENT,
            corner_radius=9,
            font=ctk.CTkFont(size=11, weight="bold")
        )

    def section(self, parent, title):
        ctk.CTkLabel(
            parent,
            text=title.upper(),
            text_color=self.MUTED,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=14, pady=(13, 5))

    def make_scroll(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(
            tab, fg_color="transparent"
        )
        scroll.grid(
            row=0, column=0,
            sticky="nsew", padx=4, pady=(4, 0)
        )
        return scroll

    def make_apply_footer(self, tab, command):
        tab.grid_columnconfigure(0, weight=1)

        footer = ctk.CTkFrame(
            tab, fg_color=self.PANEL,
            corner_radius=0, height=65
        )
        footer.grid(
            row=1, column=0,
            sticky="ew", padx=0, pady=0
        )
        footer.grid_propagate(False)

        button = ctk.CTkButton(
            footer,
            text="✓  UYGULA",
            command=command,
            height=46,
            fg_color=self.GREEN,
            hover_color=self.GREEN_HOVER,
            text_color="white",
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        button.pack(
            fill="x", expand=True,
            padx=12, pady=9
        )

    def make_slider(
        self, parent, title,
        minimum, maximum, value,
        suffix=""
    ):
        self.section(parent, title)

        slider = ctk.CTkSlider(
            parent,
            from_=minimum,
            to=maximum,
            command=lambda v: label.configure(
                text=f"{int(v)}{suffix}"
            )
        )
        slider.pack(fill="x", padx=15, pady=5)
        slider.set(value)

        label = ctk.CTkLabel(
            parent,
            text=f"{int(value)}{suffix}",
            text_color=self.MUTED
        )
        label.pack(anchor="e", padx=15)

        return slider

    # =====================================================
    # METİN
    # =====================================================

    def build_text_tab(self):

        tab = self.tabs.tab("Metin")
        scroll = self.make_scroll(tab)

        self.section(scroll, "Filigran metni")

        self.text_entry = ctk.CTkEntry(
            scroll,
            placeholder_text="Filigran metnini yaz...",
            height=38
        )
        self.text_entry.pack(
            fill="x", padx=13, pady=5
        )
        self.text_entry.insert(0, "© Filigran Studio")

        self.section(scroll, "Yazı tipi")

        self.font_menu = ctk.CTkOptionMenu(
            scroll,
            values=self.FONTS
        )
        self.font_menu.pack(
            fill="x", padx=13, pady=5
        )
        self.font_menu.set("Arial")

        self.text_size = self.make_slider(
            scroll, "Yazı boyutu",
            10, 250, 48, " px"
        )

        self.text_opacity = self.make_slider(
            scroll, "Opaklık",
            5, 100, 80, "%"
        )

        self.section(scroll, "Yazı rengi")

        color_row = ctk.CTkFrame(
            scroll, fg_color="transparent"
        )
        color_row.pack(fill="x", padx=13, pady=6)

        self.text_color_label = ctk.CTkLabel(
            color_row, text=self.text_color
        )
        self.text_color_label.pack(side="left")

        self.make_button(
            color_row, "Renk seç",
            self.choose_text_color,
            self.PANEL3, width=100
        ).pack(side="right")

        self.section(scroll, "Yazı biçimi")

        self.text_bold = ctk.CTkCheckBox(
            scroll, text="Kalın yazı"
        )
        self.text_bold.pack(
            anchor="w", padx=14, pady=5
        )

        self.text_italic = ctk.CTkCheckBox(
            scroll, text="İtalik yazı"
        )
        self.text_italic.pack(
            anchor="w", padx=14, pady=5
        )

        self.make_apply_footer(
            tab, self.apply_text
        )

    def apply_text(self):

        if self.original is None:
            self.show_no_image()
            return

        text = self.text_entry.get().strip()

        if not text:
            messagebox.showwarning(
                "Uyarı", "Önce metin gir."
            )
            return

        layer = self.get_selected_or_create("text")

        layer.update({
            "type": "text",
            "text": text,
            "font": self.font_menu.get(),
            "size": int(self.text_size.get()),
            "opacity": int(self.text_opacity.get()),
            "color": self.text_color,
            "bold": self.text_bold.get(),
            "italic": self.text_italic.get()
        })

        self.select_layer(layer["id"])
        self.finish_apply("Metin ayarları uygulandı.")

    def choose_text_color(self):

        result = colorchooser.askcolor(
            color=self.text_color,
            title="Metin rengi"
        )

        if result and result[1]:
            self.text_color = result[1]
            self.text_color_label.configure(
                text=self.text_color
            )

    # =====================================================
    # LOGO
    # =====================================================

    def build_logo_tab(self):

        tab = self.tabs.tab("Logo")
        scroll = self.make_scroll(tab)

        self.section(scroll, "Logo görseli")

        self.logo_name = ctk.CTkLabel(
            scroll,
            text="Henüz logo seçilmedi",
            text_color=self.MUTED,
            wraplength=270
        )
        self.logo_name.pack(
            anchor="w", padx=14, pady=7
        )

        self.make_button(
            scroll, "＋ Logo yükle",
            self.load_logo, self.ACCENT
        ).pack(fill="x", padx=13, pady=5)

        self.logo_size = self.make_slider(
            scroll, "Logo genişliği",
            5, 100, 25, "%"
        )

        self.logo_opacity = self.make_slider(
            scroll, "Logo opaklığı",
            5, 100, 90, "%"
        )

        self.logo_rotation = self.make_slider(
            scroll, "Döndürme",
            -180, 180, 0, "°"
        )

        self.make_apply_footer(
            tab, self.apply_logo
        )

    def load_logo(self):

        path = filedialog.askopenfilename(
            title="Logo seç",
            filetypes=[
                ("Görseller", "*.png *.jpg *.jpeg *.webp *.bmp"),
                ("Tüm dosyalar", "*.*")
            ]
        )

        if not path:
            return

        try:
            self.logo_original = Image.open(
                path
            ).convert("RGBA")

            self.logo_path = path

            self.logo_name.configure(
                text=os.path.basename(path)
            )

            self.set_status("Logo yüklendi.")

        except Exception as exc:
            messagebox.showerror(
                "Logo hatası", str(exc)
            )

    def apply_logo(self):

        if self.original is None:
            self.show_no_image()
            return

        if self.logo_original is None:
            messagebox.showwarning(
                "Logo", "Önce bir logo yükle."
            )
            return

        layer = self.get_selected_or_create("logo")

        layer.update({
            "type": "logo",
            "size": int(self.logo_size.get()),
            "opacity": int(self.logo_opacity.get()),
            "rotation": int(self.logo_rotation.get()),
            "path": self.logo_path
        })

        self.select_layer(layer["id"])
        self.finish_apply("Logo ayarları uygulandı.")

    # =====================================================
    # İKON
    # =====================================================

    def build_icon_tab(self):

        tab = self.tabs.tab("İkon")
        scroll = self.make_scroll(tab)

        self.section(scroll, "İkon seçimi")

        self.icon_menu = ctk.CTkOptionMenu(
            scroll,
            values=self.ICON_OPTIONS,
            width=180
        )
        self.icon_menu.pack(
            fill="x", padx=13, pady=5
        )
        self.icon_menu.set("★")

        self.icon_preview = ctk.CTkLabel(
            scroll,
            text="★",
            font=ctk.CTkFont(
                family="Segoe UI Symbol",
                size=45
            ),
            text_color=self.icon_color
        )
        self.icon_preview.pack(pady=10)

        self.icon_menu.configure(
            command=lambda value:
            self.icon_preview.configure(text=value)
        )

        self.icon_size = self.make_slider(
            scroll, "İkon boyutu",
            10, 250, 65, " px"
        )

        self.icon_opacity = self.make_slider(
            scroll, "Opaklık",
            5, 100, 100, "%"
        )

        self.icon_rotation = self.make_slider(
            scroll, "Döndürme",
            -180, 180, 0, "°"
        )

        self.section(scroll, "İkon rengi")

        self.icon_color_label = ctk.CTkLabel(
            scroll, text=self.icon_color
        )
        self.icon_color_label.pack(
            anchor="w", padx=14, pady=4
        )

        self.make_button(
            scroll, "Renk seç",
            self.choose_icon_color,
            self.PANEL3
        ).pack(fill="x", padx=13, pady=5)

        self.make_button(
            scroll, "＋ İkon Katmanı Oluştur",
            self.add_icon_layer, self.PANEL2
        ).pack(fill="x", padx=13, pady=10)

        self.make_apply_footer(
            tab, self.apply_icon
        )

    def choose_icon_color(self):

        result = colorchooser.askcolor(
            color=self.icon_color,
            title="İkon rengi"
        )

        if result and result[1]:
            self.icon_color = result[1]
            self.icon_color_label.configure(
                text=self.icon_color
            )
            self.icon_preview.configure(
                text_color=self.icon_color
            )

    def add_icon_layer(self):

        if self.original is None:
            self.show_no_image()
            return

        layer = self.new_layer("icon")

        layer.update({
            "icon": self.icon_menu.get(),
            "size": int(self.icon_size.get()),
            "opacity": int(self.icon_opacity.get()),
            "rotation": int(self.icon_rotation.get()),
            "color": self.icon_color,
            "font": "Segoe UI Symbol"
        })

        self.select_layer(layer["id"])
        self.finish_apply("İkon katmanı oluşturuldu.")

    def apply_icon(self):

        if self.original is None:
            self.show_no_image()
            return

        layer = self.find_layer(self.selected_layer)

        if layer is None or layer.get("type") != "icon":
            layer = self.new_layer("icon")

        layer.update({
            "icon": self.icon_menu.get(),
            "size": int(self.icon_size.get()),
            "opacity": int(self.icon_opacity.get()),
            "rotation": int(self.icon_rotation.get()),
            "color": self.icon_color,
            "font": "Segoe UI Symbol"
        })

        self.select_layer(layer["id"])
        self.finish_apply("İkon ayarları uygulandı.")

    # =====================================================
    # KONUM
    # =====================================================

    def build_position_tab(self):

        tab = self.tabs.tab("Konum")
        scroll = self.make_scroll(tab)

        self.section(scroll, "Katman konumu")

        self.position_x = self.make_slider(
            scroll, "Yatay konum",
            0, 100, 50, "%"
        )

        self.position_y = self.make_slider(
            scroll, "Dikey konum",
            0, 100, 50, "%"
        )

        self.section(scroll, "Hazır konumlar")

        self.position_menu = ctk.CTkOptionMenu(
            scroll,
            values=self.POSITIONS,
            command=self.set_position_preset
        )
        self.position_menu.pack(
            fill="x", padx=13, pady=5
        )
        self.position_menu.set("Orta")

        self.make_apply_footer(
            tab, self.apply_position
        )

    def set_position_preset(self, value):

        mapping = {
            "Sol üst": (8, 10),
            "Üst orta": (50, 10),
            "Sağ üst": (92, 10),
            "Sol orta": (8, 50),
            "Orta": (50, 50),
            "Sağ orta": (92, 50),
            "Sol alt": (8, 90),
            "Alt orta": (50, 90),
            "Sağ alt": (92, 90)
        }

        x, y = mapping.get(value, (50, 50))

        self.position_x.set(x)
        self.position_y.set(y)

    def apply_position(self):

        layer = self.find_layer(self.selected_layer)

        if layer is None:
            messagebox.showinfo(
                "Konum", "Önce bir katman seç."
            )
            return

        layer["x"] = self.position_x.get() / 100
        layer["y"] = self.position_y.get() / 100

        self.finish_apply("Katman konumu uygulandı.")

    # =====================================================
    # EFEKTLER
    # =====================================================

    def build_effects_tab(self):

        tab = self.tabs.tab("Efektler")
        scroll = self.make_scroll(tab)

        self.section(scroll, "Gölge")

        self.effect_shadow = ctk.CTkCheckBox(
            scroll, text="Gölge efekti"
        )
        self.effect_shadow.pack(
            anchor="w", padx=14, pady=6
        )

        self.shadow_blur = self.make_slider(
            scroll, "Gölge bulanıklığı",
            0, 30, 8, " px"
        )

        self.shadow_opacity = self.make_slider(
            scroll, "Gölge yoğunluğu",
            0, 100, 65, "%"
        )

        self.section(scroll, "Kontur")

        self.effect_outline = ctk.CTkCheckBox(
            scroll, text="Kontur efekti"
        )
        self.effect_outline.pack(
            anchor="w", padx=14, pady=6
        )

        self.outline_size = self.make_slider(
            scroll, "Kontur kalınlığı",
            1, 12, 2, " px"
        )

        self.section(scroll, "Işık efektleri")

        self.effect_glow = ctk.CTkCheckBox(
            scroll, text="Parlama efekti"
        )
        self.effect_glow.pack(
            anchor="w", padx=14, pady=6
        )

        self.glow_strength = self.make_slider(
            scroll, "Parlama yoğunluğu",
            1, 30, 10, " px"
        )

        self.section(scroll, "Arka plan")

        self.effect_plate = ctk.CTkCheckBox(
            scroll, text="Yarı saydam arka plan"
        )
        self.effect_plate.pack(
            anchor="w", padx=14, pady=6
        )

        self.plate_opacity = self.make_slider(
            scroll, "Arka plan opaklığı",
            5, 100, 35, "%"
        )

        self.plate_padding = self.make_slider(
            scroll, "Arka plan boşluğu",
            0, 40, 12, " px"
        )

        self.make_apply_footer(
            tab, self.apply_effects
        )

    def apply_effects(self):

        layer = self.find_layer(self.selected_layer)

        if layer is None:
            messagebox.showinfo(
                "Efektler", "Önce bir katman seç."
            )
            return

        layer["effects"] = {
            "shadow": self.effect_shadow.get(),
            "shadow_blur": int(self.shadow_blur.get()),
            "shadow_opacity": int(self.shadow_opacity.get()),
            "outline": self.effect_outline.get(),
            "outline_size": int(self.outline_size.get()),
            "glow": self.effect_glow.get(),
            "glow_strength": int(self.glow_strength.get()),
            "plate": self.effect_plate.get(),
            "plate_opacity": int(self.plate_opacity.get()),
            "plate_padding": int(self.plate_padding.get())
        }

        self.finish_apply("Efektler uygulandı.")

    # =====================================================
    # DIŞA AKTAR
    # =====================================================

    def build_export_tab(self):

        tab = self.tabs.tab("Dışa Aktar")
        scroll = self.make_scroll(tab)

        self.section(scroll, "Dosya biçimi")

        self.export_format = ctk.CTkOptionMenu(
            scroll,
            values=[
                "PNG", "JPG", "JPEG",
                "WEBP", "BMP", "TIFF"
            ]
        )
        self.export_format.pack(
            fill="x", padx=13, pady=5
        )
        self.export_format.set("PNG")

        self.section(scroll, "Kalite")

        self.export_quality = self.make_slider(
            scroll, "Görsel kalitesi",
            10, 100, 95, "%"
        )

        self.section(scroll, "Boyut")

        self.export_size = ctk.CTkOptionMenu(
            scroll,
            values=[
                "Orijinali koru",
                "1920 px genişlik",
                "1600 px genişlik",
                "1280 px genişlik",
                "1024 px genişlik",
                "800 px genişlik",
                "640 px genişlik"
            ]
        )
        self.export_size.pack(
            fill="x", padx=13, pady=5
        )
        self.export_size.set("Orijinali koru")

        self.section(scroll, "Ölçeklendirme")

        self.resize_mode = ctk.CTkOptionMenu(
            scroll,
            values=["Oranı koru", "Kırp", "Esnet"]
        )
        self.resize_mode.pack(
            fill="x", padx=13, pady=5
        )

        self.section(scroll, "DPI")

        self.export_dpi = ctk.CTkOptionMenu(
            scroll,
            values=["72", "96", "150", "300", "600"]
        )
        self.export_dpi.pack(
            fill="x", padx=13, pady=5
        )
        self.export_dpi.set("300")

        self.make_button(
            scroll, "Preset Kaydet",
            self.save_preset, self.PANEL2
        ).pack(fill="x", padx=13, pady=5)

        self.make_button(
            scroll, "Preset Yükle",
            self.load_preset, self.PANEL2
        ).pack(fill="x", padx=13, pady=5)

        ctk.CTkLabel(
            scroll,
            text="Dışa aktarma ayarları kaydetme sırasında kullanılır.",
            text_color=self.MUTED,
            wraplength=280,
            justify="left"
        ).pack(anchor="w", padx=14, pady=12)

    # =====================================================
    # KATMAN SİSTEMİ
    # =====================================================

    def new_layer(self, layer_type):

        self.layer_counter += 1

        layer = {
            "id": self.layer_counter,
            "type": layer_type,
            "x": 0.5,
            "y": 0.5,
            "visible": True,
            "effects": {}
        }

        if layer_type == "text":
            layer.update({
                "text": "Filigran",
                "font": "Arial",
                "size": 48,
                "opacity": 80,
                "color": "#FFFFFF",
                "bold": False,
                "italic": False
            })

        elif layer_type == "icon":
            layer.update({
                "icon": "★",
                "font": "Segoe UI Symbol",
                "size": 65,
                "opacity": 100,
                "rotation": 0,
                "color": "#FFFFFF"
            })

        elif layer_type == "logo":
            layer.update({
                "size": 25,
                "opacity": 90,
                "rotation": 0,
                "path": self.logo_path
            })

        self.layers.append(layer)

        return layer

    def get_selected_or_create(self, layer_type):

        layer = self.find_layer(self.selected_layer)

        if layer is not None and layer.get("type") == layer_type:
            return layer

        return self.new_layer(layer_type)

    def find_layer(self, layer_id):

        if layer_id is None:
            return None

        for layer in self.layers:
            if layer["id"] == layer_id:
                return layer

        return None

    def add_text_layer(self):

        if self.original is None:
            self.show_no_image()
            return

        layer = self.new_layer("text")
        self.select_layer(layer["id"])
        self.finish_apply("Yeni metin katmanı oluşturuldu.")

    def select_layer(self, layer_id):

        layer = self.find_layer(layer_id)

        if layer is None:
            return

        self.selected_layer = layer_id

        self.position_x.set(layer["x"] * 100)
        self.position_y.set(layer["y"] * 100)

        self.refresh_layers()
        self.render_preview()

    def delete_layer(self):

        if self.selected_layer is None:
            return

        self.layers = [
            layer for layer in self.layers
            if layer["id"] != self.selected_layer
        ]

        self.selected_layer = (
            self.layers[-1]["id"]
            if self.layers else None
        )

        self.refresh_layers()
        self.render_preview()
        self.set_status("Katman silindi.")

    def toggle_visibility(self, layer_id):

        layer = self.find_layer(layer_id)

        if layer is None:
            return

        layer["visible"] = not layer["visible"]

        self.refresh_layers()
        self.render_preview()

    def refresh_layers(self):

        for widget in self.layer_list.winfo_children():
            widget.destroy()

        for layer in self.layers:

            selected = layer["id"] == self.selected_layer

            row = ctk.CTkFrame(
                self.layer_list,
                fg_color=self.PANEL3 if selected else "transparent",
                corner_radius=8
            )
            row.pack(fill="x", pady=3)

            names = {
                "text": "T  Metin",
                "logo": "▧  Logo",
                "icon": "★  İkon"
            }

            ctk.CTkButton(
                row,
                text=names.get(layer["type"], "Katman"),
                anchor="w",
                fg_color="transparent",
                hover_color=self.PANEL2,
                command=lambda i=layer["id"]: self.select_layer(i)
            ).pack(
                side="left", fill="x",
                expand=True, padx=5, pady=4
            )

            ctk.CTkButton(
                row,
                text="◉" if layer["visible"] else "○",
                width=32,
                fg_color="transparent",
                hover_color=self.PANEL2,
                command=lambda i=layer["id"]: self.toggle_visibility(i)
            ).pack(side="right", padx=4)

    # =====================================================
    # YAZI TİPİ VE GÖRSEL OLUŞTURMA
    # =====================================================

    def get_font(self, font_name, size):

        filename = self.FONT_FILES.get(
            font_name, "arial.ttf"
        )

        paths = [
            os.path.join("C:/Windows/Fonts", filename),
            filename,
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/seguisym.ttf"
        ]

        for path in paths:
            try:
                return ImageFont.truetype(
                    path, max(1, int(size))
                )
            except Exception:
                continue

        return ImageFont.load_default()

    def create_text_layer(self, layer):

        text = layer.get("text", "")

        if not text:
            return None

        font = self.get_font(
            layer.get("font", "Arial"),
            layer.get("size", 48)
        )

        if layer.get("bold"):
            bold_font = self.get_font(
                "Arial Black", layer.get("size", 48)
            )
            font = bold_font

        dummy = Image.new("RGBA", (10, 10))
        draw = ImageDraw.Draw(dummy)

        bbox = draw.textbbox((0, 0), text, font=font)

        padding = 25

        width = max(1, bbox[2] - bbox[0] + padding * 2)
        height = max(1, bbox[3] - bbox[1] + padding * 2)

        image = Image.new(
            "RGBA", (width, height), (0, 0, 0, 0)
        )

        draw = ImageDraw.Draw(image)

        x = padding - bbox[0]
        y = padding - bbox[1]

        color = ImageColor.getrgb(
            layer.get("color", "#FFFFFF")
        )

        opacity = int(
            255 * layer.get("opacity", 80) / 100
        )

        draw.text(
            (x, y),
            text,
            font=font,
            fill=color + (opacity,)
        )

        return image

    def create_icon_layer(self, layer):

        icon = layer.get("icon", "★")

        font = self.get_font(
            "Segoe UI Symbol",
            layer.get("size", 65)
        )

        dummy = Image.new("RGBA", (10, 10))
        draw = ImageDraw.Draw(dummy)

        bbox = draw.textbbox((0, 0), icon, font=font)

        padding = 15

        width = max(1, bbox[2] - bbox[0] + padding * 2)
        height = max(1, bbox[3] - bbox[1] + padding * 2)

        image = Image.new(
            "RGBA", (width, height), (0, 0, 0, 0)
        )

        draw = ImageDraw.Draw(image)

        color = ImageColor.getrgb(
            layer.get("color", "#FFFFFF")
        )

        opacity = int(
            255 * layer.get("opacity", 100) / 100
        )

        draw.text(
            (padding - bbox[0], padding - bbox[1]),
            icon,
            font=font,
            fill=color + (opacity,)
        )

        return image

    def create_logo_layer(self, layer):

        if not self.logo_original:
            return None

        width = max(
            1,
            int(
                self.original.width *
                layer.get("size", 25) / 100
            )
        )

        ratio = width / self.logo_original.width

        height = max(
            1,
            int(self.logo_original.height * ratio)
        )

        image = self.logo_original.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

        opacity = int(
            255 * layer.get("opacity", 90) / 100
        )

        alpha = image.getchannel("A").point(
            lambda p: int(p * opacity / 255)
        )

        image.putalpha(alpha)

        return image

    # =====================================================
    # EFEKT UYGULAMA
    # =====================================================

    def apply_layer_effects(self, image, effects):

        if not effects:
            return image

        effects = effects or {}

        if effects.get("plate"):

            padding = effects.get("plate_padding", 12)

            plate = Image.new(
                "RGBA",
                (
                    image.width + padding * 2,
                    image.height + padding * 2
                ),
                (0, 0, 0, 0)
            )

            draw = ImageDraw.Draw(plate)

            draw.rounded_rectangle(
                (
                    0, 0,
                    plate.width - 1,
                    plate.height - 1
                ),
                radius=12,
                fill=(
                    0, 0, 0,
                    int(
                        255 *
                        effects.get("plate_opacity", 35) / 100
                    )
                )
            )

            plate.alpha_composite(image, (padding, padding))
            image = plate

        if effects.get("outline"):

            alpha = image.getchannel("A")

            size = effects.get("outline_size", 2)

            expanded = alpha.filter(
                ImageFilter.MaxFilter(size * 2 + 1)
            )

            outline = Image.new(
                "RGBA", image.size,
                (0, 0, 0, 0)
            )

            outline.putalpha(expanded)

            outline.alpha_composite(image)

            image = outline

        if effects.get("shadow"):

            blur = effects.get("shadow_blur", 8)

            alpha = image.getchannel("A")

            shadow_alpha = alpha.point(
                lambda p: int(
                    p * effects.get("shadow_opacity", 65) / 100
                )
            )

            shadow_alpha = shadow_alpha.filter(
                ImageFilter.GaussianBlur(blur)
            )

            shadow = Image.new(
                "RGBA", image.size,
                (0, 0, 0, 0)
            )

            shadow.putalpha(shadow_alpha)

            shadow.alpha_composite(image)

            image = shadow

        if effects.get("glow"):

            blur = effects.get("glow_strength", 10)

            alpha = image.getchannel("A")

            glow_alpha = alpha.filter(
                ImageFilter.GaussianBlur(blur)
            )

            glow = Image.new(
                "RGBA", image.size,
                (255, 255, 255, 0)
            )

            glow.putalpha(glow_alpha)

            glow.alpha_composite(image)

            image = glow

        return image

    # =====================================================
    # FİLİGRAN BİRLEŞTİRME
    # =====================================================

    def make_layer_image(self, layer):

        layer_type = layer.get("type")

        if layer_type == "text":
            image = self.create_text_layer(layer)

        elif layer_type == "icon":
            image = self.create_icon_layer(layer)

        elif layer_type == "logo":
            image = self.create_logo_layer(layer)

        else:
            return None

        if image is None:
            return None

        rotation = layer.get("rotation", 0)

        if rotation:
            image = image.rotate(
                rotation,
                expand=True,
                resample=Image.Resampling.BICUBIC
            )

        image = self.apply_layer_effects(
            image, layer.get("effects", {})
        )

        return image

    def apply_watermarks(self):

        if self.original is None:
            return None

        canvas = self.original.copy().convert("RGBA")

        for layer in self.layers:

            if not layer.get("visible", True):
                continue

            image = self.make_layer_image(layer)

            if image is None:
                continue

            x = int(
                layer.get("x", 0.5) * canvas.width
                - image.width / 2
            )

            y = int(
                layer.get("y", 0.5) * canvas.height
                - image.height / 2
            )

            left = max(0, x)
            top = max(0, y)
            right = min(canvas.width, x + image.width)
            bottom = min(canvas.height, y + image.height)

            if right <= left or bottom <= top:
                continue

            cropped = image.crop((
                left - x,
                top - y,
                right - x,
                bottom - y
            ))

            canvas.alpha_composite(
                cropped, (left, top)
            )

        return canvas

    # =====================================================
    # ÖNİZLEME
    # =====================================================

    def render_preview(self):

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        if self.original is None:

            width = max(300, self.canvas.winfo_width())
            height = max(250, self.canvas.winfo_height())

            self.canvas.create_text(
                width / 2,
                height / 2 - 15,
                text="Fotoğrafını buraya yükle",
                fill="#52627B",
                font=("Arial", 20, "bold")
            )

            self.canvas.create_text(
                width / 2,
                height / 2 + 20,
                text="PNG  •  JPG  •  WEBP  •  BMP  •  TIFF",
                fill="#52627B",
                font=("Arial", 10)
            )

            return

        display = (
            self.original.copy()
            if self.show_original
            else self.apply_watermarks()
        )

        cw = max(100, self.canvas.winfo_width() - 25)
        ch = max(100, self.canvas.winfo_height() - 25)

        scale = min(
            cw / display.width,
            ch / display.height
        )

        width = max(1, int(display.width * scale))
        height = max(1, int(display.height * scale))

        preview = display.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

        self.preview_photo = ImageTk.PhotoImage(preview)

        x0 = (self.canvas.winfo_width() - width) // 2
        y0 = (self.canvas.winfo_height() - height) // 2

        self.preview_box = (x0, y0, width, height)

        self.canvas.create_image(
            x0, y0,
            image=self.preview_photo,
            anchor="nw"
        )

        if not self.show_original:

            for layer in self.layers:

                if not layer.get("visible", True):
                    continue

                image = self.make_layer_image(layer)

                if image is None:
                    continue

                factor = width / self.original.width

                preview_w = max(
                    1, int(image.width * factor)
                )
                preview_h = max(
                    1, int(image.height * factor)
                )

                cx = x0 + int(layer["x"] * width)
                cy = y0 + int(layer["y"] * height)

                selected = (
                    layer["id"] == self.selected_layer
                )

                color = (
                    self.ACCENT
                    if selected else "#8190A8"
                )

                self.canvas.create_rectangle(
                    cx - preview_w / 2 - 5,
                    cy - preview_h / 2 - 5,
                    cx + preview_w / 2 + 5,
                    cy + preview_h / 2 + 5,
                    outline=color,
                    dash=(4, 3),
                    width=2
                )

        self.dimensions_label.configure(
            text=f"{self.original.width} × {self.original.height} px"
        )

    # =====================================================
    # SÜRÜKLEME
    # =====================================================

    def start_drag(self, event):

        if self.original is None or self.show_original:
            return

        x0, y0, width, height = self.preview_box

        if not (
            x0 <= event.x <= x0 + width
            and y0 <= event.y <= y0 + height
        ):
            return

        candidates = []

        for layer in self.layers:

            if not layer.get("visible", True):
                continue

            cx = x0 + layer["x"] * width
            cy = y0 + layer["y"] * height

            distance = (
                abs(event.x - cx)
                + abs(event.y - cy)
            )

            candidates.append((
                distance, layer, cx, cy
            ))

        if not candidates:
            return

        _, layer, cx, cy = min(
            candidates, key=lambda item: item[0]
        )

        self.selected_layer = layer["id"]

        self.dragging = True

        self.drag_offset = (
            event.x - cx,
            event.y - cy
        )

        self.position_x.set(layer["x"] * 100)
        self.position_y.set(layer["y"] * 100)

        self.refresh_layers()
        self.render_preview()

    def drag_layer(self, event):

        if not self.dragging or self.original is None:
            return

        x0, y0, width, height = self.preview_box

        x = (
            event.x - self.drag_offset[0] - x0
        ) / max(1, width)

        y = (
            event.y - self.drag_offset[1] - y0
        ) / max(1, height)

        x = min(1, max(0, x))
        y = min(1, max(0, y))

        layer = self.find_layer(self.selected_layer)

        if layer is None:
            return

        layer["x"] = x
        layer["y"] = y

        self.position_x.set(x * 100)
        self.position_y.set(y * 100)

        self.render_preview()

    def stop_drag(self, event):
        self.dragging = False

    # =====================================================
    # UYGULAMA VE DURUM
    # =====================================================

    def finish_apply(self, message):

        self.show_original = False

        self.refresh_layers()
        self.render_preview()

        self.set_status(message)

    def set_status(self, message):

        if hasattr(self, "status_label"):
            self.status_label.configure(text=message)

    def show_no_image(self):

        messagebox.showinfo(
            "Bilgi",
            "Önce bir fotoğraf yükle."
        )

    # =====================================================
    # FOTOĞRAF AÇMA
    # =====================================================

    def open_image(self):

        path = filedialog.askopenfilename(
            title="Fotoğraf seç",
            filetypes=[
                (
                    "Görseller",
                    "*.png *.jpg *.jpeg *.webp *.bmp *.tiff"
                ),
                ("Tüm dosyalar", "*.*")
            ]
        )

        if not path:
            return

        try:

            self.original = Image.open(
                path
            ).convert("RGBA")

            self.source_path = path
            self.result = None
            self.show_original = False

            self.file_label.configure(
                text=os.path.basename(path)
            )

            self.layers.clear()
            self.selected_layer = None

            self.refresh_layers()
            self.render_preview()

            self.set_status(
                f"Fotoğraf yüklendi • "
                f"{self.original.width} × "
                f"{self.original.height}"
            )

        except Exception as exc:

            messagebox.showerror(
                "Açma hatası", str(exc)
            )

    # =====================================================
    # KARŞILAŞTIRMA
    # =====================================================

    def toggle_comparison(self):

        if self.original is None:
            return

        self.show_original = not self.show_original

        self.render_preview()

        self.set_status(
            "Orijinal görüntü gösteriliyor."
            if self.show_original
            else "Filigranlı önizleme gösteriliyor."
        )

    # =====================================================
    # DIŞA AKTARMA
    # =====================================================

    def prepare_export(self):

        if self.original is None:
            self.show_no_image()
            return None

        image = self.apply_watermarks()

        choice = self.export_size.get()

        if choice != "Orijinali koru":

            target_width = int(choice.split()[0])

            if self.resize_mode.get() == "Esnet":

                ratio = target_width / image.width

                target_height = int(
                    image.height * ratio
                )

                image = image.resize(
                    (target_width, target_height),
                    Image.Resampling.LANCZOS
                )

            elif self.resize_mode.get() == "Kırp":

                ratio = target_width / image.width

                target_height = int(
                    image.height * ratio
                )

                image = image.resize(
                    (target_width, target_height),
                    Image.Resampling.LANCZOS
                )

            else:

                if image.width > target_width:

                    ratio = target_width / image.width

                    image = image.resize(
                        (
                            target_width,
                            int(image.height * ratio)
                        ),
                        Image.Resampling.LANCZOS
                    )

        return image

    def export_image(self):

        image = self.prepare_export()

        if image is None:
            return

        fmt = self.export_format.get()

        extensions = {
            "PNG": ".png",
            "JPG": ".jpg",
            "JPEG": ".jpeg",
            "WEBP": ".webp",
            "BMP": ".bmp",
            "TIFF": ".tiff"
        }

        ext = extensions[fmt]

        path = filedialog.asksaveasfilename(
            title="Filigranlı görseli kaydet",
            defaultextension=ext,
            initialfile="filigranli_gorsel" + ext,
            filetypes=[
                (fmt, "*" + ext),
                ("Tüm dosyalar", "*.*")
            ]
        )

        if not path:
            return

        try:

            quality = int(self.export_quality.get())

            if fmt in ("JPG", "JPEG"):

                background = Image.new(
                    "RGB", image.size, "white"
                )

                background.paste(
                    image,
                    mask=image.getchannel("A")
                )

                background.save(
                    path,
                    quality=quality,
                    dpi=(
                        int(self.export_dpi.get()),
                        int(self.export_dpi.get())
                    )
                )

            elif fmt == "WEBP":

                image.save(
                    path,
                    quality=quality,
                    method=6
                )

            else:

                image.save(
                    path,
                    dpi=(
                        int(self.export_dpi.get()),
                        int(self.export_dpi.get())
                    )
                )

            self.result = image

            self.set_status(
                f"Kaydedildi • {os.path.basename(path)}"
            )

            messagebox.showinfo(
                "Tamamlandı",
                "Görsel başarıyla dışa aktarıldı."
            )

        except Exception as exc:

            messagebox.showerror(
                "Dışa aktarma hatası",
                str(exc)
            )

    # =====================================================
    # TOPLU İŞLEM
    # =====================================================

    def batch_process(self):

        paths = filedialog.askopenfilenames(
            title="Fotoğrafları seç",
            filetypes=[
                (
                    "Görseller",
                    "*.png *.jpg *.jpeg *.webp *.bmp *.tiff"
                )
            ]
        )

        if not paths:
            return

        folder = filedialog.askdirectory(
            title="Çıktı klasörünü seç"
        )

        if not folder:
            return

        fmt = self.export_format.get()

        extensions = {
            "PNG": ".png",
            "JPG": ".jpg",
            "JPEG": ".jpeg",
            "WEBP": ".webp",
            "BMP": ".bmp",
            "TIFF": ".tiff"
        }

        success = 0
        failed = []

        current_original = self.original
        current_path = self.source_path

        for path in paths:

            try:

                self.original = Image.open(
                    path
                ).convert("RGBA")

                image = self.prepare_export()

                if fmt in ("JPG", "JPEG"):

                    rgb = Image.new(
                        "RGB", image.size, "white"
                    )

                    rgb.paste(
                        image,
                        mask=image.getchannel("A")
                    )

                    image = rgb

                output = os.path.join(
                    folder,
                    os.path.splitext(
                        os.path.basename(path)
                    )[0]
                    + "_filigran"
                    + extensions[fmt]
                )

                if fmt == "WEBP":

                    image.save(
                        output,
                        quality=int(self.export_quality.get())
                    )

                elif fmt in ("JPG", "JPEG"):

                    image.save(
                        output,
                        quality=int(self.export_quality.get())
                    )

                else:

                    image.save(output)

                success += 1

            except Exception as exc:

                failed.append(
                    f"{os.path.basename(path)}: {exc}"
                )

        self.original = current_original
        self.source_path = current_path

        self.render_preview()

        self.set_status(
            f"Toplu işlem tamamlandı • "
            f"{success} başarılı, {len(failed)} hatalı"
        )

        detail = f"{success} görsel kaydedildi."

        if failed:
            detail += (
                "\n\nHatalar:\n"
                + "\n".join(failed[:5])
            )

        messagebox.showinfo(
            "Toplu işlem tamamlandı",
            detail
        )

    # =====================================================
    # PRESET SİSTEMİ
    # =====================================================

    def save_preset(self):

        if not self.layers:
            messagebox.showinfo(
                "Preset", "Kaydedilecek katman bulunamadı."
            )
            return

        path = filedialog.asksaveasfilename(
            title="Preset kaydet",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")]
        )

        if not path:
            return

        try:

            data = {
                "layers": self.layers,
                "layer_counter": self.layer_counter
            }

            with open(
                path, "w", encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            self.set_status("Preset kaydedildi.")

        except Exception as exc:

            messagebox.showerror(
                "Preset hatası", str(exc)
            )

    def load_preset(self):

        path = filedialog.askopenfilename(
            title="Preset yükle",
            filetypes=[("JSON", "*.json")]
        )

        if not path:
            return

        try:

            with open(
                path, "r", encoding="utf-8"
            ) as file:

                data = json.load(file)

            self.layers = data.get("layers", [])

            self.layer_counter = data.get(
                "layer_counter",
                len(self.layers)
            )

            self.selected_layer = (
                self.layers[-1]["id"]
                if self.layers else None
            )

            self.refresh_layers()
            self.render_preview()

            self.set_status("Preset yüklendi.")

        except Exception as exc:

            messagebox.showerror(
                "Preset hatası", str(exc)
            )

    # =====================================================
    # KISAYOLLAR
    # =====================================================

    def bind_shortcuts(self):

        self.bind(
            "<Control-o>",
            lambda event: self.open_image()
        )

        self.bind(
            "<Control-s>",
            lambda event: self.export_image()
        )

        self.bind(
            "<Delete>",
            lambda event: self.delete_layer()
        )

        self.bind(
            "<Escape>",
            lambda event: self.render_preview()
        )


if __name__ == "__main__":

    app = FiligranStudio()
    app.mainloop()
    