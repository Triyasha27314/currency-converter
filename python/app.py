"""Smart Currency Converter — Tkinter project entry point."""
from datetime import datetime
from decimal import DecimalException
from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser

from converter import CURRENCIES, RateClient, RateError, convert_amount, parse_amount
from history import History, COLUMNS, make_activity_figure


class CurrencyApp:
    def __init__(self, root):
        self.root = root
        self.client = RateClient()
        self.history = History()
        self.responses = Queue()
        root.title("Smart Currency Converter")
        root.geometry("610x700")
        root.minsize(480, 640)
        root.configure(bg="#f2edf9")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#ffffff")
        style.configure("TLabel", background="#ffffff", foreground="#342744",
                        font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"))
        style.configure("Result.TLabel", font=("Segoe UI", 17, "bold"), foreground="#634190")
        style.configure("Accent.TButton", background="#7653a6", foreground="white",
                        font=("Segoe UI", 11, "bold"), padding=10)
        style.map("Accent.TButton", background=[("active", "#5e3e89"), ("disabled", "#b7a6cb")])
        style.configure("TButton", padding=7)
        style.configure("TCheckbutton", background="#ffffff", foreground="#342744")

        card = ttk.Frame(root, padding=28)
        card.pack(expand=True, fill="both", padx=28, pady=26)
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)
        ttk.Label(card, text="Currency Converter", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 18))
        ttk.Label(card, text="Amount").grid(row=1, column=0, columnspan=2, sticky="w")
        self.amount = tk.StringVar(value="100")
        entry = ttk.Entry(card, textvariable=self.amount, font=("Segoe UI", 15))
        entry.grid(row=2, column=0, columnspan=2, sticky="ew", ipady=7, pady=(5, 17))
        self.source, self.target = tk.StringVar(value="USD"), tk.StringVar(value="INR")
        ttk.Label(card, text="From").grid(row=3, column=0, sticky="w")
        ttk.Label(card, text="To").grid(row=3, column=1, sticky="w", padx=(12, 0))
        ttk.Combobox(card, textvariable=self.source, values=CURRENCIES,
                     state="readonly").grid(row=4, column=0, sticky="ew", pady=6, ipady=5)
        ttk.Combobox(card, textvariable=self.target, values=CURRENCIES,
                     state="readonly").grid(row=4, column=1, sticky="ew", padx=(12, 0), pady=6, ipady=5)
        self.demo = tk.BooleanVar(value=False)
        ttk.Checkbutton(card, text="Offline demo (fixed sample rates)", variable=self.demo).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=8)
        self.convert_button = ttk.Button(card, text="Convert", style="Accent.TButton",
                                         command=self.convert)
        self.convert_button.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(3, 10))
        ttk.Button(card, text="Swap currencies", command=self.swap).grid(
            row=7, column=0, columnspan=2, sticky="ew")
        self.result = tk.StringVar(value="—")
        self.status = tk.StringVar(value="Latest published rates • not market quotes")
        ttk.Label(card, textvariable=self.result, style="Result.TLabel",
                  wraplength=430).grid(row=8, column=0, columnspan=2, sticky="w", pady=(21, 5))
        ttk.Label(card, textvariable=self.status, wraplength=430).grid(
            row=9, column=0, columnspan=2, sticky="w", pady=(0, 16))
        ttk.Separator(card).grid(row=10, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        ttk.Button(card, text="Show history", command=self.show_history).grid(
            row=11, column=0, sticky="ew")
        ttk.Button(card, text="Show graph", command=self.show_graph).grid(
            row=11, column=1, sticky="ew", padx=(12, 0))
        ttk.Button(card, text="Export history as CSV", command=self.export_history).grid(
            row=12, column=0, columnspan=2, sticky="ew", pady=8)
        link = tk.Label(card, text="Rates By Exchange Rate API", fg="#634190",
                        bg="white", cursor="hand2", font=("Segoe UI", 9, "underline"))
        link.grid(row=13, column=0, columnspan=2, sticky="w", pady=(10, 0))
        link.bind("<Button-1>", lambda _e: webbrowser.open("https://www.exchangerate-api.com"))
        root.bind("<Return>", lambda _e: self.convert())
        entry.focus_set()
        root.after(80, self.poll)

    def swap(self):
        source, target = self.source.get(), self.target.get()
        self.source.set(target)
        self.target.set(source)

    def convert(self):
        if self.convert_button.instate(["disabled"]):
            return
        try:
            amount = parse_amount(self.amount.get())
        except ValueError as exc:
            self.result.set("Invalid amount")
            self.status.set(str(exc))
            return
        source, target, demo = self.source.get(), self.target.get(), self.demo.get()
        self.convert_button.state(["disabled"])
        self.result.set("Converting…")
        self.status.set("Using fixed demo rates" if demo else "Fetching latest published rate")
        # Tkinter widgets are only touched on the main thread.
        def work():
            try:
                result, rate, rate_date = convert_amount(amount, source, target, self.client, demo)
                self.responses.put(("ok", amount, source, target, demo, result, rate, rate_date))
            except (RateError, ValueError, DecimalException) as exc:
                self.responses.put(("error", str(exc)))
        Thread(target=work, daemon=True).start()

    def poll(self):
        try:
            item = self.responses.get_nowait()
        except Empty:
            pass
        else:
            self.convert_button.state(["!disabled"])
            if item[0] == "error":
                self.result.set("Conversion unavailable")
                self.status.set(item[1])
            else:
                _, amount, source, target, demo, result, rate, rate_date = item
                self.result.set(f"{amount:,.2f} {source} = {result:,.2f} {target}")
                self.status.set(f"1 {source} = {rate:.6g} {target} • {rate_date}")
                self.history.add(**{
                    "Time": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "Amount": str(amount), "From": source, "To": target,
                    "Result": str(result), "Rate": str(rate),
                    "Mode": "Demo" if demo else "API", "Rate date": rate_date,
                })
        self.root.after(80, self.poll)

    def show_history(self):
        if self.history.frame.empty:
            messagebox.showinfo("History", "Make a conversion first.")
            return
        window = tk.Toplevel(self.root)
        window.title("Conversion history")
        window.geometry("1000x350")
        tree = ttk.Treeview(window, columns=COLUMNS, show="headings")
        for col in COLUMNS:
            tree.heading(col, text=col)
            tree.column(col, width=125, minwidth=60)
        for record in self.history.frame.itertuples(index=False, name=None):
            tree.insert("", "end", values=record)
        scroll_y = ttk.Scrollbar(window, orient="vertical", command=tree.yview)
        scroll_x = ttk.Scrollbar(window, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        window.rowconfigure(0, weight=1)
        window.columnconfigure(0, weight=1)
        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

    def show_graph(self):
        counts = self.history.pair_counts()
        if counts.empty:
            messagebox.showinfo("Graph", "Make a conversion first.")
            return
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        window = tk.Toplevel(self.root)
        window.title("Conversion activity")
        fig = make_activity_figure(counts)
        canvas = FigureCanvasTkAgg(fig, master=window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def export_history(self):
        if self.history.frame.empty:
            messagebox.showinfo("Export", "Make a conversion first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV file", "*.csv")])
        if path:
            try:
                self.history.export(path)
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc))
            else:
                messagebox.showinfo("Exported", "Conversion history saved.")


if __name__ == "__main__":
    root = tk.Tk()
    CurrencyApp(root)
    root.mainloop()
