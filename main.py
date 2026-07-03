import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import matplotlib
matplotlib.use("TkAgg") 
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# 1. MODEL DATA (OOP CONCEPTS)
# ==========================================

class User:
    def __init__(self, username, password):
        self.username = username
        self.__password = password 

    def check_password(self, input_password):
        return self.__password == input_password
    
    def to_dict(self):
        return {"username": self.username, "password": self.__password}

class DataRecord:
    def __init__(self, id_record):
        self.id_record = id_record

    def to_dict(self):
        return {"id": self.id_record, "tipe": "umum"}

class PenyakitRecord(DataRecord):
    def __init__(self, id_record, petani, komoditas, penyakit):
        super().__init__(id_record) 
        self.petani = petani
        self.komoditas = komoditas
        self.penyakit = penyakit

    def to_dict(self):
        d = super().to_dict()
        d.update({"tipe": "penyakit", "petani": self.petani, "komoditas": self.komoditas, "penyakit": self.penyakit})
        return d

class CuacaRecord(DataRecord):
    def __init__(self, id_record, kabupaten, suhu, angin, waktu):
        super().__init__(id_record)
        self.kabupaten = kabupaten
        self.suhu = float(suhu)
        self.angin = float(angin)
        self.waktu = waktu 

    def to_dict(self):
        d = super().to_dict()
        d.update({
            "tipe": "cuaca", 
            "kabupaten": self.kabupaten, 
            "suhu": self.suhu, 
            "angin": self.angin,
            "waktu": self.waktu
        })
        return d
    
    def kesimpulan_cuaca(self):
        if self.suhu > 30:
            return "Panas"
        elif self.suhu >= 26:
            if self.angin >= 15:
                return "Cerah Berangin"
            else:
                return "Cerah"
        else: 
            if self.angin >= 15:
                return "Hujan"
            else:
                return "Mendung"

# ==========================================
# 2. GUI & LIST OF OBJECT MANAGER
# ==========================================

class AgroClimaCareApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ACC - AgroClimaCare")
        self.root.geometry("1150x750") 
        self.root.configure(bg="#F3F4F6")

        self.users = []
        self.koleksi_penyakit = []
        self.koleksi_cuaca = []
        self.nav_buttons = {}
        
        self.file_db = "acc_database.json"
        self.muat_data()

        self.current_frame = None
        self.show_login_page()

    def muat_data(self):
        if os.path.exists(self.file_db) and os.path.getsize(self.file_db) > 0:
            try:
                with open(self.file_db, 'r') as f:
                    data = json.load(f)
                    self.users = [User(u['username'], u['password']) for u in data.get('users', [])]
                    for d in data.get('records', []):
                        if d['tipe'] == 'penyakit':
                            self.koleksi_penyakit.append(PenyakitRecord(d['id'], d['petani'], d['komoditas'], d['penyakit']))
                        elif d['tipe'] == 'cuaca':
                            self.koleksi_cuaca.append(CuacaRecord(d['id'], d['kabupaten'], d['suhu'], d['angin'], d.get('waktu', 'Siang')))
            except Exception as e:
                print("Gagal memuat database JSON:", e)

    def simpan_data(self):
        try:
            records = [p.to_dict() for p in self.koleksi_penyakit] + [c.to_dict() for c in self.koleksi_cuaca]
            data_to_save = {"users": [u.to_dict() for u in self.users], "records": records}
            with open(self.file_db, 'w') as f:
                json.dump(data_to_save, f, indent=4)
        except Exception as e:
            print("Gagal menyimpan data:", e)

    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()

    # --- DESAIN HALAMAN LOGIN & REGISTER ---
    def show_login_page(self):
        self.clear_frame()
        # Mengatur agar frame utama mengisi seluruh layar
        self.current_frame = tk.Frame(self.root, bg="#E8F5E9")
        self.current_frame.pack(fill=tk.BOTH, expand=True)

        # Frame bagian dalam untuk menempatkan form di tengah
        inner = tk.Frame(self.current_frame, bg="#E8F5E9")
        inner.pack(expand=True)

        tk.Label(inner, text="🌱 AgroClimaCare", font=("Helvetica", 32, "bold"), bg="#E8F5E9", fg="#2E7D32").pack(pady=(0, 30))
        
        tk.Label(inner, text="Username", font=("Helvetica", 11), bg="#E8F5E9", fg="#333333").pack(pady=(10, 2))
        ent_user = tk.Entry(inner, font=("Helvetica", 12), width=30)
        ent_user.pack(pady=5, ipady=3)
        
        tk.Label(inner, text="Password", font=("Helvetica", 11), bg="#E8F5E9", fg="#333333").pack(pady=(10, 2))
        ent_pass = tk.Entry(inner, show="*", font=("Helvetica", 12), width=30)
        ent_pass.pack(pady=5, ipady=3)

        def proses_login():
            for user in self.users:
                if user.username == ent_user.get() and user.check_password(ent_pass.get()):
                    self.show_main_dashboard(); return
            messagebox.showerror("Error", "Username atau Password salah!")

        tk.Button(inner, text="Login", bg="#4CAF50", fg="white", font=("Helvetica", 12, "bold"), command=proses_login, width=28, cursor="hand2").pack(pady=(30, 15), ipady=5)
        tk.Button(inner, text="Belum punya akun? Register di sini", bg="#E8F5E9", fg="#2E7D32", font=("Helvetica", 10, "underline"), borderwidth=0, command=self.show_register_page, cursor="hand2").pack()

    def show_register_page(self):
        self.clear_frame()
        # Mengatur agar frame utama mengisi seluruh layar
        self.current_frame = tk.Frame(self.root, bg="#E8F5E9")
        self.current_frame.pack(fill=tk.BOTH, expand=True)

        # Frame bagian dalam untuk menempatkan form di tengah
        inner = tk.Frame(self.current_frame, bg="#E8F5E9")
        inner.pack(expand=True)

        tk.Label(inner, text="🌱 Register ACC", font=("Helvetica", 32, "bold"), bg="#E8F5E9", fg="#2E7D32").pack(pady=(0, 30))
        
        tk.Label(inner, text="Username Baru", font=("Helvetica", 11), bg="#E8F5E9", fg="#333333").pack(pady=(10, 2))
        ent_user = tk.Entry(inner, font=("Helvetica", 12), width=30)
        ent_user.pack(pady=5, ipady=3)
        
        tk.Label(inner, text="Password Baru", font=("Helvetica", 11), bg="#E8F5E9", fg="#333333").pack(pady=(10, 2))
        ent_pass = tk.Entry(inner, show="*", font=("Helvetica", 12), width=30)
        ent_pass.pack(pady=5, ipady=3)

        def proses_register():
            if ent_user.get() and ent_pass.get():
                self.users.append(User(ent_user.get(), ent_pass.get())); self.simpan_data()
                messagebox.showinfo("Sukses", "Registrasi berhasil!"); self.show_login_page()
            else:
                messagebox.showwarning("Peringatan", "Username dan Password tidak boleh kosong!")

        tk.Button(inner, text="Daftar Sekarang", bg="#2E7D32", fg="white", font=("Helvetica", 12, "bold"), command=proses_register, width=28, cursor="hand2").pack(pady=(30, 15), ipady=5)
        tk.Button(inner, text="Kembali ke halaman Login", bg="#E8F5E9", fg="#555555", font=("Helvetica", 10, "underline"), borderwidth=0, command=self.show_login_page, cursor="hand2").pack()


    # --- DESAIN NAVIGASI DASHBOARD ---
    def show_main_dashboard(self):
        self.clear_frame()
        self.current_frame = tk.Frame(self.root, bg="#F3F4F6")
        self.current_frame.pack(fill=tk.BOTH, expand=True)
        
        header = tk.Frame(self.current_frame, bg="#2E7D32", height=50)
        header.pack(fill=tk.X)
        tk.Button(header, text="Logout", bg="#ff4c4c", fg="white", font=("Helvetica", 9, "bold"), borderwidth=0, command=self.show_login_page, cursor="hand2", padx=15, pady=5).pack(side=tk.RIGHT, padx=20, pady=10)

        body_frame = tk.Frame(self.current_frame, bg="#F3F4F6")
        body_frame.pack(fill=tk.BOTH, expand=True)

        self.sidebar = tk.Frame(body_frame, bg="white", width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        self.main_content = tk.Frame(body_frame, bg="#F3F4F6")
        self.main_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=20)

        tk.Label(self.sidebar, text="MENU UTAMA", font=("Helvetica", 10, "bold"), fg="#888888", bg="white", anchor="w").pack(fill=tk.X, padx=20, pady=(20, 10))

        self.nav_buttons.clear()
        self.create_nav_item("Penyakit", "🦠 Penyakit Tanaman", lambda: self.switch_page("Penyakit", self.setup_penyakit_page))
        self.create_nav_item("Cuaca", "🌦️ Prediksi Cuaca", lambda: self.switch_page("Cuaca", self.setup_cuaca_page))

        self.switch_page("Penyakit", self.setup_penyakit_page)

    def create_nav_item(self, id_menu, text, command):
        btn_frame = tk.Frame(self.sidebar, bg="white")
        btn_frame.pack(fill=tk.X, pady=2)

        indicator = tk.Frame(btn_frame, bg="white", width=4)
        indicator.pack(side=tk.LEFT, fill=tk.Y)

        btn = tk.Button(btn_frame, text=text, bg="white", fg="#444444", font=("Helvetica", 11, "bold"), anchor="w", borderwidth=0, cursor="hand2", command=command, padx=15, pady=12)
        btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.nav_buttons[id_menu] = {"frame": btn_frame, "indicator": indicator, "btn": btn}

    def switch_page(self, id_menu, page_setup_func):
        for key, elements in self.nav_buttons.items():
            elements["indicator"].config(bg="white")
            elements["btn"].config(bg="white", fg="#444444")
            elements["frame"].config(bg="white")

        active = self.nav_buttons[id_menu]
        active["indicator"].config(bg="#2E7D32") 
        active["btn"].config(bg="#E8F5E9", fg="#2E7D32") 
        active["frame"].config(bg="#E8F5E9")

        for widget in self.main_content.winfo_children():
            widget.destroy()
        
        page_setup_func(self.main_content)

    # --- HALAMAN PENYAKIT TANAMAN ---
    def setup_penyakit_page(self, frame):
        left_frame = tk.Frame(frame, bg="white", width=360)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left_frame.pack_propagate(False)
        
        inner_left = tk.Frame(left_frame, bg="white")
        inner_left.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(inner_left, text="Tambah Data Penyakit", font=("Helvetica", 14, "bold"), bg="white", fg="#2E7D32").pack(anchor="w", pady=(0, 15))
        
        tk.Label(inner_left, text="Nama Petani:", bg="white", anchor="w").pack(fill=tk.X)
        e_petani = tk.Entry(inner_left, font=("Helvetica", 11)); e_petani.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(inner_left, text="Komoditas:", bg="white", anchor="w").pack(fill=tk.X)
        e_komo = tk.Entry(inner_left, font=("Helvetica", 11)); e_komo.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(inner_left, text="Penyakit Tanaman:", bg="white", anchor="w").pack(fill=tk.X)
        e_peny = tk.Entry(inner_left, font=("Helvetica", 11)); e_peny.pack(fill=tk.X, pady=(0, 15))
        
        tk.Button(inner_left, text="Simpan Data", bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold"), borderwidth=0, cursor="hand2", command=lambda: tambah(), pady=8).pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(inner_left, text="Data Petani Terdaftar:", font=("Helvetica", 11, "bold"), bg="white").pack(anchor="w", pady=(5,5))
        
        tree_frame = tk.Frame(inner_left)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scroll_y = tk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        tree_penyakit = ttk.Treeview(tree_frame, columns=("Petani", "Komoditas", "Penyakit"), show="headings", yscrollcommand=scroll_y.set)
        scroll_y.config(command=tree_penyakit.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        tree_penyakit.heading("Petani", text="Petani")
        tree_penyakit.heading("Komoditas", text="Komoditas")
        tree_penyakit.heading("Penyakit", text="Penyakit")
        tree_penyakit.column("Petani", width=90, anchor="w")
        tree_penyakit.column("Komoditas", width=90, anchor="w")
        tree_penyakit.column("Penyakit", width=110, anchor="w")
        tree_penyakit.pack(fill=tk.BOTH, expand=True)

        tk.Button(inner_left, text="🗑️ Hapus Terpilih", bg="#ff4c4c", fg="white", font=("Helvetica", 9, "bold"), borderwidth=0, cursor="hand2", command=lambda: hapus(), pady=5).pack(fill=tk.X, pady=(10,0))

        right_frame = tk.Frame(frame, bg="white")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        def refresh_ui():
            for row in tree_penyakit.get_children():
                tree_penyakit.delete(row)
            for p in self.koleksi_penyakit: 
                tree_penyakit.insert("", tk.END, values=(p.petani, p.komoditas, p.penyakit))
            self.render_charts(right_frame)

        def tambah():
            if e_petani.get() and e_komo.get() and e_peny.get():
                self.koleksi_penyakit.append(PenyakitRecord(f"P{len(self.koleksi_penyakit)+1}", e_petani.get(), e_komo.get(), e_peny.get()))
                self.simpan_data()
                e_petani.delete(0, tk.END); e_komo.delete(0, tk.END); e_peny.delete(0, tk.END)
                refresh_ui()

        def hapus():
            selected = tree_penyakit.selection()
            if selected:
                if messagebox.askyesno("Hapus", "Hapus data ini?"):
                    index = tree_penyakit.index(selected[0])
                    self.koleksi_penyakit.pop(index)
                    self.simpan_data()
                    refresh_ui()

        refresh_ui()

    def render_charts(self, parent_frame):
        for w in parent_frame.winfo_children(): w.destroy()
        if not self.koleksi_penyakit:
            tk.Label(parent_frame, text="Data analitik kosong. Silakan input data.", bg="white", fg="#888888").pack(expand=True); return

        c_peny = {}; c_komo = {}
        for p in self.koleksi_penyakit:
            c_peny[p.penyakit] = c_peny.get(p.penyakit, 0) + 1
            c_komo[p.komoditas] = c_komo.get(p.komoditas, 0) + 1

        fig = Figure(figsize=(8, 7), dpi=90)
        colors_p = ['#4CAF50', '#81C784', '#A5D6A7', '#C8E6C9', '#E8F5E9']
        colors_k = ['#2196F3', '#64B5F6', '#90CAF9', '#BBDEFB', '#E3F2FD']

        # Grafik 1: Grafik Penyakit
        ax1 = fig.add_subplot(221)
        ax1.bar(list(c_peny.keys()), list(c_peny.values()), color='#4CAF50')
        ax1.set_title("Grafik Penyakit", fontsize=10, fontweight='bold')
        ax1.set_xticks(range(len(c_peny)))
        ax1.set_xticklabels(list(c_peny.keys()), rotation=45, ha="right", fontsize=8) 
        
        # Grafik 2: Persentase penyakit
        ax2 = fig.add_subplot(222)
        ax2.pie(list(c_peny.values()), labels=list(c_peny.keys()), autopct='%1.1f%%', colors=colors_p, textprops={'fontsize': 8})
        ax2.set_title("Persentase penyakit", fontsize=10, fontweight='bold')

        # Grafik 3: Grafik Komoditas
        ax3 = fig.add_subplot(223)
        ax3.bar(list(c_komo.keys()), list(c_komo.values()), color='#2196F3')
        ax3.set_title("Grafik Komoditas", fontsize=10, fontweight='bold')
        ax3.set_xticks(range(len(c_komo)))
        ax3.set_xticklabels(list(c_komo.keys()), rotation=45, ha="right", fontsize=8) 

        # Grafik 4: Persentase Komoditas
        ax4 = fig.add_subplot(224)
        ax4.pie(list(c_komo.values()), labels=list(c_komo.keys()), autopct='%1.1f%%', colors=colors_k, textprops={'fontsize': 8})
        ax4.set_title("Persentase Komoditas", fontsize=10, fontweight='bold')

        fig.tight_layout(pad=3.0)
        canvas = FigureCanvasTkAgg(fig, master=parent_frame); canvas.draw(); canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # --- HALAMAN PREDIKSI CUACA ---
    def setup_cuaca_page(self, frame):
        form = tk.Frame(frame, bg="white", width=360)
        form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        form.pack_propagate(False)
        
        inner_form = tk.Frame(form, bg="white")
        inner_form.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(inner_form, text="Input Cuaca (Jawa Timur)", font=("Helvetica", 14, "bold"), bg="white", fg="#2E7D32").pack(anchor="w", pady=(0, 15))
        
        tk.Label(inner_form, text="Kota/Kabupaten:", bg="white", anchor="w").pack(fill=tk.X)
        e_kab = tk.Entry(inner_form, font=("Helvetica", 11)); e_kab.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(inner_form, text="Waktu Pengamatan:", bg="white", anchor="w").pack(fill=tk.X)
        c_waktu = ttk.Combobox(inner_form, values=["Pagi", "Siang", "Sore", "Malam"], state="readonly", font=("Helvetica", 10)); c_waktu.set("Siang"); c_waktu.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(inner_form, text="Suhu (°C):", bg="white", anchor="w").pack(fill=tk.X)
        e_suhu = tk.Entry(inner_form, font=("Helvetica", 11)); e_suhu.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(inner_form, text="Kecepatan Angin (km/j):", bg="white", anchor="w").pack(fill=tk.X)
        e_angin = tk.Entry(inner_form, font=("Helvetica", 11)); e_angin.pack(fill=tk.X, pady=(0, 15))
        
        tk.Button(inner_form, text="Simpan Cuaca", bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold"), borderwidth=0, cursor="hand2", command=lambda: tambah(), pady=8).pack(fill=tk.X)

        right_frame = tk.Frame(frame, bg="white")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        inner_right = tk.Frame(right_frame, bg="white")
        inner_right.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(inner_right, text="Daftar Data Cuaca Wilayah", font=("Helvetica", 14, "bold"), bg="white", fg="#333333").pack(anchor="w", pady=(0, 15))
        
        tree_frame_c = tk.Frame(inner_right)
        tree_frame_c.pack(fill=tk.BOTH, expand=True)

        scroll_yc = tk.Scrollbar(tree_frame_c, orient=tk.VERTICAL)
        tree_cuaca = ttk.Treeview(tree_frame_c, columns=("Waktu", "Kab", "Suhu", "Angin", "Status"), show="headings", yscrollcommand=scroll_yc.set)
        scroll_yc.config(command=tree_cuaca.yview)
        scroll_yc.pack(side=tk.RIGHT, fill=tk.Y)

        tree_cuaca.heading("Waktu", text="Waktu")
        tree_cuaca.heading("Kab", text="Kota/Kabupaten")
        tree_cuaca.heading("Suhu", text="Suhu (°C)")
        tree_cuaca.heading("Angin", text="Angin (km/j)")
        tree_cuaca.heading("Status", text="Status Cuaca")

        tree_cuaca.column("Waktu", width=70, anchor="center")
        tree_cuaca.column("Kab", width=120, anchor="w")
        tree_cuaca.column("Suhu", width=80, anchor="center")
        tree_cuaca.column("Angin", width=100, anchor="center")
        tree_cuaca.column("Status", width=120, anchor="center")
        tree_cuaca.pack(fill=tk.BOTH, expand=True)

        def refresh():
            for row in tree_cuaca.get_children():
                tree_cuaca.delete(row)
            for c in self.koleksi_cuaca: 
                tree_cuaca.insert("", tk.END, values=(c.waktu, c.kabupaten, c.suhu, c.angin, c.kesimpulan_cuaca()))

        def tambah():
            try:
                self.koleksi_cuaca.append(CuacaRecord(f"C{len(self.koleksi_cuaca)+1}", e_kab.get(), e_suhu.get(), e_angin.get(), c_waktu.get()))
                self.simpan_data()
                e_kab.delete(0, tk.END); e_suhu.delete(0, tk.END); e_angin.delete(0, tk.END); c_waktu.set("Siang")
                refresh()
            except ValueError: 
                messagebox.showerror("Error", "Input suhu dan angin harus berupa angka valid.")

        def hapus():
            selected = tree_cuaca.selection()
            if selected:
                if messagebox.askyesno("Hapus", "Hapus data ini?"):
                    index = tree_cuaca.index(selected[0])
                    self.koleksi_cuaca.pop(index)
                    self.simpan_data()
                    refresh()

        tk.Button(inner_right, text="🗑️ Hapus Data Terpilih", bg="#ff4c4c", fg="white", font=("Helvetica", 9, "bold"), borderwidth=0, cursor="hand2", command=hapus, pady=5).pack(side=tk.RIGHT, anchor="n", pady=(15, 0))
        
        refresh()

if __name__ == "__main__":
    root = tk.Tk(); app = AgroClimaCareApp(root); root.mainloop()