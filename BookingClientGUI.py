import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import urllib.error
import json

API_URL = "http://localhost:8080/api/bookings"

# --- API KOMMUNIKÁCIÓ (Backend hívások) ---

def api_get_bookings():
    """Lekéri az összes foglalást a szervertől."""
    try:
        with urllib.request.urlopen(API_URL) as response:
            data = response.read().decode('utf-8')
            return json.loads(data)
    except urllib.error.URLError:
        messagebox.showerror("Hiba", "Nem sikerült csatlakozni a szerverhez!\nFut a Java alkalmazás?")
        return []

def api_create_booking(name, date, time):
    """Elküldi az új foglalást (POST)."""
    data = {
        'name': name,
        'date': date,
        'time': time
    }
    json_data = json.dumps(data).encode('utf-8')
    
    req = urllib.request.Request(
        API_URL, 
        data=json_data, 
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            return True, "Sikeres foglalás!"
    except urllib.error.HTTPError as e:
        # Ha a szerver hibát dob (pl. validáció vagy ütközés)
        error_msg = e.read().decode('utf-8')
        return False, f"Hiba történt: {error_msg}"
    except Exception as e:
        return False, str(e)

def api_delete_booking(booking_id):
    """Töröl egy foglalást ID alapján (DELETE)."""
    delete_url = f"{API_URL}/{booking_id}"
    req = urllib.request.Request(delete_url, method='DELETE')
    
    try:
        with urllib.request.urlopen(req) as response:
            return True, "Sikeres törlés!"
    except urllib.error.HTTPError as e:
        return False, f"Nem sikerült a törlés: {e.code}"
    except Exception as e:
        return False, str(e)

# --- GRAFIKUS FELÜLET (GUI) ---

class BookingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Időpontfoglaló Kliens (Python)")
        self.root.geometry("600x500")

        # 1. Címsor
        lbl_title = tk.Label(root, text="Szolgáltatás-orientált Foglaló Rendszer", font=("Arial", 16, "bold"))
        lbl_title.pack(pady=10)

        # 2. Adatbeviteli űrlap keret
        frame_input = tk.Frame(root, bd=2, relief=tk.GROOVE)
        frame_input.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(frame_input, text="Név:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_name = tk.Entry(frame_input, width=30)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_input, text="Dátum (ÉÉÉÉ-HH-NN):").grid(row=1, column=0, padx=5, pady=5)
        self.entry_date = tk.Entry(frame_input, width=30)
        self.entry_date.insert(0, "2025-12-25") # Alapértelmezett érték
        self.entry_date.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_input, text="Idő (ÓÓ:PP):").grid(row=2, column=0, padx=5, pady=5)
        self.entry_time = tk.Entry(frame_input, width=30)
        self.entry_time.insert(0, "10:00")
        self.entry_time.grid(row=2, column=1, padx=5, pady=5)

        btn_add = tk.Button(frame_input, text="Foglalás Mentése", bg="#4CAF50", fg="white", command=self.add_booking)
        btn_add.grid(row=3, column=0, columnspan=2, pady=10, sticky="WE")

        # 3. Lista (Táblázat)
        frame_list = tk.Frame(root)
        frame_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("id", "name", "date", "time")
        self.tree = ttk.Treeview(frame_list, columns=columns, show="headings")
        
        self.tree.heading("id", text="ID")
        self.tree.column("id", width=50)
        self.tree.heading("name", text="Ügyfél Neve")
        self.tree.heading("date", text="Dátum")
        self.tree.heading("time", text="Időpont")
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Görgetősáv
        scrollbar = ttk.Scrollbar(frame_list, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 4. Alsó gombok
        frame_actions = tk.Frame(root)
        frame_actions.pack(fill=tk.X, padx=10, pady=10)

        btn_refresh = tk.Button(frame_actions, text="Lista Frissítése", command=self.load_data)
        btn_refresh.pack(side=tk.LEFT, padx=5)

        btn_delete = tk.Button(frame_actions, text="Kijelölt Törlése", bg="#f44336", fg="white", command=self.delete_selected)
        btn_delete.pack(side=tk.RIGHT, padx=5)

        # Induláskor töltsük be az adatokat
        self.load_data()

    def load_data(self):
        """Törli a táblázatot és újratölti az API-ból."""
        # Régi adatok törlése a nézetből
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Új adatok lekérése
        bookings = api_get_bookings()
        
        # Adatok betöltése a táblázatba
        for b in bookings:
            # Az API-ból visszakapott 'appointmentTime' egy hosszú string (pl. 2025-12-25T10:00:00)
            # Szétválasztjuk dátumra és időre a szebb megjelenítésért
            full_time = b.get('appointmentTime', '')
            display_date = full_time.split('T')[0] if 'T' in full_time else full_time
            display_time = full_time.split('T')[1] if 'T' in full_time else ''

            self.tree.insert("", tk.END, values=(b['id'], b['clientName'], display_date, display_time))

    def add_booking(self):
        """Adatok kiolvasása és küldése."""
        name = self.entry_name.get()
        date = self.entry_date.get()
        time = self.entry_time.get()

        success, message = api_create_booking(name, date, time)
        
        if success:
            messagebox.showinfo("Siker", message)
            self.load_data() # Lista frissítése
        else:
            messagebox.showerror("Hiba", message)

    def delete_selected(self):
        """A kijelölt sor ID-jának megszerzése és törlése."""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Figyelem", "Válassz ki egy sort a törléshez!")
            return

        # Az ID kinyerése a kiválasztott sorból
        item_data = self.tree.item(selected_item)
        booking_id = item_data['values'][0] # Az első oszlop az ID

        if messagebox.askyesno("Megerősítés", f"Biztosan törölni akarod a(z) {booking_id}. számú foglalást?"):
            success, message = api_delete_booking(booking_id)
            if success:
                self.load_data()
            else:
                messagebox.showerror("Hiba", message)

# --- INDÍTÁS ---
if __name__ == "__main__":
    root = tk.Tk()
    app = BookingApp(root)
    root.mainloop()