import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import time
import winsound
import threading 
import pyttsx3 
import menu_data as data

# =============================================================================
# 🗣️ TTS & 알림 시스템
# =============================================================================
def speak(text):
    """일반적인 음성 안내 (비동기 실행)"""
    def _run():
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 150) # 말하기 속도
            engine.say(text)
            engine.runAndWait()
        except: pass
    threading.Thread(target=_run, daemon=True).start()

def notify_customer_voice(order_no, menu_name):
    """★ 2초 알림음 후 '음식이 나왔습니다' 안내 (전광판용) ★"""
    def _run():
        try:
            # 2초간 알림음 (띵동~ 느낌)
            for _ in range(4):
                winsound.Beep(1000, 300)
                time.sleep(0.2)
            
            # 음성 안내 설정
            engine = pyttsx3.init()
            engine.setProperty('rate', 140)
            
            # [수정] 메뉴명을 언급하지 않고 '음식이'로 통일
            msg = f"{order_no}번 고객님. 주문하신 음식이 나왔습니다."
            
            engine.say(msg)
            engine.runAndWait()
        except: pass

    threading.Thread(target=_run, daemon=True).start()

# =============================================================================
# 🎨 스타일 설정
# =============================================================================
COLORS = {
    "bg_main": "#ffffff",       
    "bg_cart": "#f8f9fa",       
    "accent": "#ff4d4d",        
    "tab_bg": "#ffeebb",        
    "tab_selected": "#ffaa00",  
    "text_main": "#212529",     
    "cooking": "#ffc107",       
    "ready": "#28a745",         
}

def setup_korean_font(root):
    style = ttk.Style()
    style.theme_use('default')
    style.configure("TNotebook", background=COLORS["bg_main"], borderwidth=0)
    style.configure("TNotebook.Tab", font=("맑은 고딕", 13, "bold"), padding=[30, 15], background="#eeeeee")
    style.map("TNotebook.Tab", background=[("selected", COLORS["tab_selected"])], foreground=[("selected", "white")])
    
    style.configure("Treeview", font=("맑은 고딕", 11), rowheight=30, background="white")
    style.configure("Treeview.Heading", font=("맑은 고딕", 12, "bold"), background="#495057", foreground="white", relief="flat")
    style.map("Treeview", background=[('selected', COLORS["tab_selected"])])

# =============================================================================
# 1. 고객 호출 전광판 (Display)
# =============================================================================
class DisplayMonitor:
    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("고객 호출 화면")
        self.window.geometry("800x500+450+50") 
        self.window.configure(bg="#111111")
        self.setup_ui()

    def setup_ui(self):
        tk.Label(self.window, text="주문 번호 안내", font=("맑은 고딕", 28, "bold"), bg="#111111", fg="white").pack(pady=20)
        container = tk.Frame(self.window, bg="#111111")
        container.pack(fill="both", expand=True, padx=30, pady=10)

        # [왼쪽] 조리 완료
        left = tk.Frame(container, bg="#111111")
        left.pack(side="left", fill="both", expand=True)
        tk.Label(left, text="조리 완료 (픽업)", font=("맑은 고딕", 22, "bold"), bg="#111111", fg=COLORS["ready"]).pack(pady=(0, 20))
        self.lbl_complete = tk.Label(left, text="-", font=("Impact", 90), bg="#111111", fg=COLORS["ready"])
        self.lbl_complete.pack(expand=True)

        tk.Frame(container, bg="#333", width=2).pack(side="left", fill="y", padx=30)

        # [오른쪽] 준비 중
        right = tk.Frame(container, bg="#111111")
        right.pack(side="right", fill="both", expand=True)
        tk.Label(right, text="준비 중...", font=("맑은 고딕", 22, "bold"), bg="#111111", fg=COLORS["cooking"]).pack(pady=(0, 20))
        self.txt_cooking = tk.Text(right, font=("맑은 고딕", 26, "bold"), bg="#111111", fg=COLORS["cooking"],
                                   height=8, width=10, relief="flat", spacing1=10)
        self.txt_cooking.pack()

    def add_cooking(self, order_no):
        self.txt_cooking.insert(tk.END, f"{order_no}번\n")
        self.txt_cooking.tag_configure("center", justify='center')
        self.txt_cooking.tag_add("center", "1.0", "end")

    def move_to_complete(self, order_no, menu_name):
        content = self.txt_cooking.get("1.0", tk.END).split('\n')
        self.txt_cooking.delete("1.0", tk.END)
        for line in content:
            if line.strip() and line.strip() != str(order_no)+"번":
                self.txt_cooking.insert(tk.END, line + "\n")
        self.txt_cooking.tag_configure("center", justify='center')
        self.txt_cooking.tag_add("center", "1.0", "end")

        self.lbl_complete.config(text=f"{order_no}번")
        self.flash_screen()
        notify_customer_voice(order_no, menu_name)

    def flash_screen(self):
        for i in range(6):
            color = "white" if i % 2 == 0 else COLORS["ready"]
            self.lbl_complete.after(i*300, lambda c=color: self.lbl_complete.config(fg=c))

# =============================================================================
# 2. 매장 관리자 (Manager)
# =============================================================================
class ManagerApp:
    def __init__(self, root, display):
        self.root = root
        self.display = display
        self.root.title("매장 관리자 [주방용]")
        self.root.geometry("600x700+1100+50") 
        self.root.configure(bg="#343a40")
        self.total_revenue = 0
        self.setup_ui()

    def setup_ui(self):
        tk.Label(self.root, text="👨‍🍳 주방 주문 현황", font=("맑은 고딕", 20, "bold"), bg="#343a40", fg="white").pack(pady=20)
        cols = ("no", "menu", "opt")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=15)
        
        self.tree.heading("no", text="번호"); self.tree.column("no", width=60, anchor="center")
        self.tree.heading("menu", text="주문 내역 전체"); self.tree.column("menu", width=350, anchor="w")
        self.tree.heading("opt", text="상태"); self.tree.column("opt", width=80, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", self.finish_order)
        tk.Label(self.root, text="* 주문을 더블클릭하면 [호출]합니다.", bg="#343a40", fg="#adb5bd").pack()
        frame_rev = tk.Frame(self.root, bg="white", height=80)
        frame_rev.pack(fill="x", side="bottom")
        self.lbl_revenue = tk.Label(frame_rev, text="총 매출: 0원", font=("맑은 고딕", 18, "bold"), bg="white", fg="blue")
        self.lbl_revenue.pack(pady=20)

    def new_order(self, order_no, cart_text, total):
        self.tree.insert("", "end", values=(order_no, cart_text, "조리중"))
        self.total_revenue += total
        self.lbl_revenue.config(text=f"총 매출: {self.total_revenue:,}원")
        self.display.add_cooking(order_no)

    def finish_order(self, event):
        sel = self.tree.selection()
        if not sel: return
        item = self.tree.item(sel[0])
        order_no = item['values'][0]
        menu_name = item['values'][1] 
        self.tree.delete(sel[0])
        self.display.move_to_complete(order_no, menu_name)

# =============================================================================
# 3. 키오스크 (Kiosk)
# =============================================================================
class KioskApp:
    def __init__(self, root, manager):
        self.window = tk.Toplevel(root)
        self.window.title("토스트 키오스크")
        self.window.geometry("1000x800+50+50")
        self.window.configure(bg=COLORS["bg_main"])
        
        self.manager = manager
        self.cart = [] 
        self.order_num = 100
        self.setup_ui()
        
    def setup_ui(self):
        left_p = tk.Frame(self.window, bg=COLORS["bg_main"])
        left_p.pack(side="left", fill="both", expand=True)

        tk.Label(left_p, text="🥪 토스트 주문 키오스크", font=("맑은 고딕", 24, "bold", "italic"), bg=COLORS["bg_main"], fg="#ffaa00").pack(pady=20, padx=20, anchor="w")

        tabs = ttk.Notebook(left_p)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)

        tab1 = tk.Frame(tabs, bg="white"); tabs.add(tab1, text=" 토스트 ")
        tab2 = tk.Frame(tabs, bg="white"); tabs.add(tab2, text=" 음료/사이드 ")

        self.create_menu_grid(tab1, data.MENU_ITEMS["토스트"], is_toast=True)
        self.create_menu_grid(tab2, data.MENU_ITEMS["음료/사이드"], is_toast=False)

        right_p = tk.Frame(self.window, bg=COLORS["bg_cart"], width=400) 
        right_p.pack(side="right", fill="y")
        right_p.pack_propagate(False)

        tk.Label(right_p, text="장바구니", font=("맑은 고딕", 16, "bold"), bg=COLORS["bg_cart"]).pack(pady=20)

        cols = ("name", "qty", "price")
        self.cart_tree = ttk.Treeview(right_p, columns=cols, show="headings", height=15)
        self.cart_tree.heading("name", text="메뉴"); self.cart_tree.column("name", width=180)
        self.cart_tree.heading("qty", text="수량"); self.cart_tree.column("qty", width=50, anchor="center")
        self.cart_tree.heading("price", text="가격"); self.cart_tree.column("price", width=80, anchor="e")
        self.cart_tree.pack(padx=10, fill="both", expand=True)
        
        self.cart_tree.bind("<Double-1>", self.delete_item_event)
        
        tk.Label(right_p, text="* 항목을 더블클릭하면 수량이 줄어듭니다.", bg=COLORS["bg_cart"], fg="#666").pack(pady=5)
        
        btn_frame = tk.Frame(right_p, bg=COLORS["bg_cart"])
        btn_frame.pack(fill="x", padx=20, pady=5)
        tk.Button(btn_frame, text="전체 취소", bg="#adb5bd", fg="white", font=("맑은 고딕", 10), relief="flat", command=self.clear_cart).pack(fill="x")

        self.lbl_total = tk.Label(right_p, text="결제금액: 0원", font=("맑은 고딕", 20, "bold"), bg=COLORS["bg_cart"], fg=COLORS["accent"])
        self.lbl_total.pack(pady=20)

        btn_pay = tk.Button(right_p, text="결제하기", font=("맑은 고딕", 18, "bold"), bg=COLORS["accent"], fg="white", relief="flat", height=2, command=self.pay_process)
        btn_pay.pack(fill="x", side="bottom", padx=20, pady=20)

    def create_menu_grid(self, parent, items, is_toast):
        for i in range(3): parent.grid_columnconfigure(i, weight=1)
        row, col = 0, 0
        for item in items:
            card = tk.Frame(parent, bg="white", bd=1, relief="solid")
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            tk.Frame(card, bg=item['color'], height=80).pack(fill="x")
            tk.Label(card, text=item['name'], font=("맑은 고딕", 12, "bold"), bg="white").pack(pady=(10,0))
            tk.Label(card, text=f"{item['price']:,}원", font=("맑은 고딕", 11), bg="white", fg="#666").pack(pady=(0,10))
            btn = tk.Button(card, text="담기", bg="#ffaa00", fg="white", relief="flat", font=("맑은 고딕", 10, "bold"),
                        command=lambda i=item, t=is_toast: self.click_menu(i, t))
            btn.pack(fill="x", padx=10, pady=(0, 10))
            col += 1
            if col > 2: col=0; row+=1

    def click_menu(self, item, is_toast):
        if is_toast: self.open_option_popup(item)
        else: self.add_to_cart(item['name'], item['price'], [])

    def open_option_popup(self, item):
        pop = tk.Toplevel(self.window)
        pop.title("토핑 추가")
        pop.geometry("400x500+300+200")
        pop.configure(bg="white")
        pop.grab_set()

        tk.Label(pop, text=f"{item['name']}\n옵션을 선택하세요", font=("맑은 고딕", 14, "bold"), bg="white").pack(pady=20)
        vars = {}
        for opt_name, opt_price in data.TOPPING_OPTIONS.items():
            var = tk.IntVar()
            vars[f"{opt_name} (+{opt_price}원)"] = (var, opt_price, opt_name)
            chk = tk.Checkbutton(pop, text=f"{opt_name} (+{opt_price}원)", variable=var, font=("맑은 고딕", 12), bg="white")
            chk.pack(anchor="w", padx=50, pady=5)

        def confirm():
            selected_opts = []
            final_price = item['price']
            for key, val in vars.items():
                if val[0].get() == 1:
                    selected_opts.append(val[2])
                    final_price += val[1]
            self.add_to_cart(item['name'], final_price, selected_opts)
            pop.destroy()
        tk.Button(pop, text="선택 완료", bg=COLORS["tab_selected"], fg="white", font=("맑은 고딕", 12, "bold"), 
                  command=confirm, height=2).pack(fill="x", side="bottom")

    def add_to_cart(self, name, price, options):
        disp_name = name
        if options: disp_name += f" ({','.join(options)})"

        found = False
        for item in self.cart:
            if item['name'] == disp_name: 
                item['qty'] += 1       
                found = True
                break
        
        if not found:
            self.cart.append({'name': disp_name, 'price': price, 'qty': 1})
            
        self.update_cart_display()

    def delete_item_event(self, event):
        sel = self.cart_tree.selection()
        if not sel: return
        
        selected_name = self.cart_tree.item(sel[0])['values'][0]
        
        for i, item in enumerate(self.cart):
            if item['name'] == selected_name:
                if item['qty'] > 1:
                    item['qty'] -= 1
                else:
                    del self.cart[i]
                break
        
        self.update_cart_display()

    def clear_cart(self):
        self.cart = []
        self.update_cart_display()

    def update_cart_display(self):
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)
            
        total = 0
        for item in self.cart:
            subtotal = item['price'] * item['qty']
            total += subtotal
            self.cart_tree.insert("", "end", values=(item['name'], item['qty'], f"{subtotal:,}"))
            
        self.lbl_total.config(text=f"결제금액: {total:,}원")
        return total

    def pay_process(self):
        if not self.cart:
            messagebox.showwarning("안내", "메뉴를 먼저 담아주세요!")
            return

        total = self.update_cart_display() 
        speak(f"총 {total}원 결제를 진행합니다.")

        if not messagebox.askyesno("결제", f"총 {total:,}원 결제하시겠습니까?"):
            return

        load_win = tk.Toplevel(self.window)
        load_win.geometry("300x150+400+300")
        load_win.title("결제 중")
        tk.Label(load_win, text="카드를 읽고 있습니다...", font=("맑은 고딕", 12)).pack(pady=20)
        pb = ttk.Progressbar(load_win, length=200, mode="determinate")
        pb.pack()
        pb.start(10)

        def process():
            time.sleep(2)
            pb.stop()
            load_win.destroy()
            self.window.after(0, self.pay_complete, total)

        threading.Thread(target=process).start()

    def pay_complete(self, total):
        full_menu_list = []
        for item in self.cart:
            full_menu_list.append(f"{item['name']} {item['qty']}개")
        
        full_menu_text = ", ".join(full_menu_list)

        self.manager.new_order(self.order_num, full_menu_text, total)

        speak(f"결제가 완료되었습니다. 주문번호는 {self.order_num}번 입니다.")
        messagebox.showinfo("결제 완료", f"결제가 완료되었습니다.\n\n주문번호: [{self.order_num}번]")
        
        self.cart = []
        self.update_cart_display()
        self.order_num += 1

# =============================================================================
# 메인 실행부
# =============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    setup_korean_font(root)
    display = DisplayMonitor(root)
    manager = ManagerApp(root, display)
    kiosk = KioskApp(root, manager)
    root.mainloop()