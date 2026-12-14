import customtkinter as ctk
from PIL import Image, ImageTk
import qrcode
import os
from tkinter import Canvas, filedialog, messagebox
import tkinter as tk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ==========================================
# KELAS TOMBOL KUSTOM
# ==========================================
class ModernPillButton(Canvas):
    def __init__(self, parent, text, icon_text, bg_color, icon_bg_color, command=None, width=250, height=50, **kwargs):
        super().__init__(parent, width=width, height=height, bg=kwargs.get('bg', '#161B22'), highlightthickness=0)
        self.command = command
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.icon_bg_color = icon_bg_color
        self.text = text
        self.icon_text = icon_text
        
        self.pill = self.create_round_rect(0, 0, width, height, radius=height//2, fill=bg_color)
        self.circle = self.create_oval(2, 2, height-2, height-2, fill=icon_bg_color, outline="")
        self.icon_id = self.create_text(height//2, height//2, text=icon_text, fill="white", font=("Arial", 16, "bold"))
        self.text_id = self.create_text(width//2 + 15, height//2, text=text, fill="white", font=("Arial", 12, "bold"))

        self.tag_bind(self.pill, "<Button-1>", self.on_click)
        self.tag_bind(self.text_id, "<Button-1>", self.on_click)
        self.tag_bind(self.icon_id, "<Button-1>", self.on_click)

    def create_round_rect(self, x1, y1, x2, y2, radius=25, **kwargs):
        points = [x1+radius, y1, x1+radius, y1, x2-radius, y1, x2-radius, y1, x2, y1, x2, y1+radius,
                  x2, y1+radius, x2, y2-radius, x2, y2-radius, x2, y2, x2-radius, y2, x2-radius, y2,
                  x1+radius, y2, x1+radius, y2, x1, y2, x1, y2-radius, x1, y2-radius, x1, y1+radius,
                  x1, y1+radius, x1, y1]
        return self.create_polygon(points, **kwargs, smooth=True)

    def on_click(self, event):
        if self.command:
            self.command()

# ==========================================
# APLIKASI UTAMA
# ==========================================
class QRCodeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("QR Code Generator")
        
        # --- UKURAN JENDELA ---
        self.WINDOW_WIDTH = 600
        self.WINDOW_HEIGHT = 500
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.resizable(False, False)

        # ==========================================
        # 1. BACKGROUND (MENYESUAIKAN WINDOW)
        # ==========================================
        # Canvas diletakkan paling belakang
        self.bg_canvas = Canvas(self, highlightthickness=0, bg="#0D1117")
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Ikat event <Configure> ke canvas. 
        # Ini akan memicu fungsi draw_bg setiap kali ukuran window berubah/dibuka.
        self.bg_canvas.bind("<Configure>", self.draw_bg)

        # ==========================================
        # 2. FRAME UTAMA
        # ==========================================
        self.main_frame = ctk.CTkFrame(
            self, 
            corner_radius=15, 
            fg_color="#161B22", 
            border_width=1, 
            border_color="#30363D"
        )
        self.main_frame.pack(pady=(20, 10), padx=40, fill="both", expand=True) 

        self.title_label = ctk.CTkLabel(
            self.main_frame, 
            text="QR Code Generator", 
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#58A6FF"
        )
        self.title_label.pack(pady=(15, 10))

        self.input_label = ctk.CTkLabel(self.main_frame, text="Enter the link:", font=ctk.CTkFont(size=13))
        self.input_label.pack(pady=(5, 2), anchor="w", padx=50)

        self.link_entry = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="https://google.com",
            width=400,
            height=35,
            border_color="#30363D"
        )
        self.link_entry.pack(pady=(0, 15))

        self.btn_generate = ModernPillButton(
            self.main_frame,
            text="GENERATE QR",
            icon_text="⚡", 
            bg_color="#1F6FEB", 
            icon_bg_color="#3B82F6", 
            command=self.generate_qr,
            width=400,
            height=40,
            bg="#161B22" 
        )
        self.btn_generate.pack(pady=5)

        self.qr_label = ctk.CTkLabel(self.main_frame, text="")
        self.qr_label.pack(pady=10)

        self.action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.action_frame.pack(pady=5)
        
        self.current_qr_image = None 

        self.btn_save = ModernPillButton(
            self.action_frame,
            text="SIMPAN",
            icon_text="💾",
            bg_color="#238636", 
            icon_bg_color="#2EA043",
            command=self.save_qr,
            width=190,
            height=40,
            bg="#161B22"
        )
        self.btn_save.grid(row=0, column=0, padx=5)

        self.btn_clear = ModernPillButton(
            self.action_frame,
            text="HAPUS",
            icon_text="✖",
            bg_color="#DA3633", 
            icon_bg_color="#F85149",
            command=self.clear_qr,
            width=190,
            height=40,
            bg="#161B22"
        )
        self.btn_clear.grid(row=0, column=1, padx=5)

        # Watermark Teks
        self.watermark_label = tk.Label(
            self, 
            text="Ikko Awinata 2026", 
            font=("Arial", 11, "bold"), 
            fg="#8B949E",          
            bg="#0D1117",          
            bd=0,                  
            highlightthickness=0   
        )
        self.watermark_label.place(relx=0.5, rely=0.97, anchor="center")

    # ==========================================
    # FUNGSI MENGGAMBAR BACKGROUND SECARA DINAMIS
    # ==========================================
    def draw_bg(self, event):
        # Ambil ukuran window/canvas yang sebenarnya saat ini
        current_width = event.width
        current_height = event.height

        # Hapus gambar/garis lama sebelum menggambar ulang
        self.bg_canvas.delete("all")

        # Opsi 1: Pakai Gambar sebagai Background
        # Hapus tanda komentar (#) di bawah jika ingin pakai gambar
        """
        bg_image_path = "bg.jpg" 
        if os.path.exists(bg_image_path):
            img = Image.open(bg_image_path).resize((current_width, current_height), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(img)
            self.bg_canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        """

        # Opsi 2: Pakai Garis Grid (Sesuai permintaan Anda sebelumnya)
        # Warna dasar background (jika tidak pakai gambar)
        self.bg_canvas.configure(bg="#0D1117")
        
        jarak_garis = 40 # Jarak antar garis grid

        # Garis Vertikal
        for i in range(0, current_width, jarak_garis):
            self.bg_canvas.create_line(i, 0, i, current_height, fill="#1F2937", width=1)
            
        # Garis Horizontal
        for i in range(0, current_height, jarak_garis):
            self.bg_canvas.create_line(0, i, current_width, i, fill="#1F2937", width=1)

    # (Fungsi generate_qr, save_qr, clear_qr tetap sama seperti sebelumnya)
    def generate_qr(self):
        data = self.link_entry.get()
        if data:
            qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
            qr.add_data(data)
            qr.make(fit=True)

            img = qr.make_image(fill_color="#000000", back_color="#FFFFFF")
            img_path = "temp_qr.png"
            img.save(img_path)
            self.current_qr_image = img_path

            img_pil = Image.open(img_path)
            ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(150, 150)) 
            self.qr_label.configure(image=ctk_img, text="")
        else:
            self.qr_label.configure(text="⚠️ Masukkan link terlebih dahulu!", image=None, text_color="#F85149")

    def save_qr(self):
        if self.current_qr_image and os.path.exists(self.current_qr_image):
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
                title="Simpan QR Code"
            )
            if file_path:
                try:
                    os.replace(self.current_qr_image, file_path)
                    messagebox.showinfo("Berhasil", "QR Code berhasil disimpan!")
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal menyimpan file: {e}")

    def clear_qr(self):
        self.qr_label.configure(image=None, text="")
        self.link_entry.delete(0, 'end')
        if self.current_qr_image and os.path.exists(self.current_qr_image):
            os.remove(self.current_qr_image)
        self.current_qr_image = None

if __name__ == "__main__":
    app = QRCodeApp()
    app.mainloop()