# Claude rehber balonu: her yerinden sürüklenen tek parça (yazı + soru kutusu)
# + tıklamayı engellemeyen "buraya bas" işareti.
# Mesaj dosyası: %LOCALAPPDATA%\ClaudeYazi\mesaj.txt
#   1. satır: başlık (örn. ADIM 2/9)   sonraki satırlar: talimat
#   "@x,y" ile başlayan satır: işaret konumu (Claude ekran görüntüsü çerçevesi, genişlik 1456)
#   dosyada yalnızca KAPAT yazarsa program kapanır.
# Soru dosyası: %LOCALAPPDATA%\ClaudeYazi\soru.txt  (kullanıcının yazdıkları, satır satır eklenir)
import ctypes, os, time, tkinter as tk

ctypes.windll.shcore.SetProcessDpiAwareness(2)
U = ctypes.windll.user32
SW, SH = U.GetSystemMetrics(0), U.GetSystemMetrics(1)
K = SW / 1456
DIR = os.path.join(os.environ['LOCALAPPDATA'], 'ClaudeYazi')
MSG = os.path.join(DIR, 'mesaj.txt')
ASK = os.path.join(DIR, 'soru.txt')
os.makedirs(DIR, exist_ok=True)
if not os.path.exists(MSG):
    open(MSG, 'w', encoding='utf-8').write('CLAUDE REHBER\nHazırlanıyor...')

def hwnd(win):
    win.update_idletasks()
    return U.GetParent(win.winfo_id()) or win.winfo_id()

def topmost(h):
    # "Masaüstünü göster" vb. küçültürse geri getir, hep üstte tut
    if U.IsIconic(h):
        U.ShowWindow(h, 4)  # SW_SHOWNOACTIVATE
    U.SetWindowPos(h, -1, 0, 0, 0, 0, 0x13)  # HWND_TOPMOST, NOMOVE|NOSIZE|NOACTIVATE

BG, FIELD, ORANGE = '#15171c', '#23262e', '#b98a63'  # soluk turuncu: koyu zeminde yarı saydam durur
fs = max(9, round(SH / 100))
root = tk.Tk()
root.overrideredirect(True)
root.attributes('-topmost', True, '-alpha', 0.82)
root.configure(bg=BG)
box = tk.Frame(root, bg=BG, highlightthickness=1, highlightbackground=ORANGE)
box.pack(fill='both', expand=True)
text = tk.Frame(box, bg=BG)
row = tk.Frame(box, bg=BG)
row.pack(side='bottom', fill='x', padx=8, pady=(2, 8))  # önce paketlenir: büyüyünce altta kalır
text.pack(fill='both', expand=True)
title = tk.Label(text, bg=BG, fg=ORANGE, font=('Segoe UI Semibold', fs), anchor='w')
title.pack(fill='x', padx=12, pady=(8, 0))
body = tk.Label(text, bg=BG, fg='#e8e8ea', font=('Segoe UI', fs), justify='left', anchor='w', wraplength=int(SW * 0.28))
body.pack(fill='x', padx=12, pady=(2, 4))

ent = tk.Entry(row, width=30, bg=FIELD, fg='#fff', insertbackground='#fff', relief='flat', font=('Segoe UI', fs))
grip = tk.Label(row, text='◢', bg=BG, fg=ORANGE, font=('Segoe UI', fs), cursor='size_nw_se')
grip.pack(side='right', anchor='s', padx=(6, 0))  # sağ alt köşeden büyüt
ent.pack(side='left', fill='x', expand=True, ipady=4)

def button(label):
    b = tk.Label(row, text=label, bg=FIELD, fg=ORANGE, font=('Segoe UI Semibold', fs), padx=10, pady=4)
    b.pack(side='left', padx=(6, 0))
    return b

def write(line):
    with open(ASK, 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + line + '\n')

def send(_=None):
    s = ent.get().strip()
    if not s:
        return
    write(s)
    ent.delete(0, 'end')
    title.config(text='Gönderildi · Claude bakıyor…')

def toggle():
    if text.winfo_manager():
        text.pack_forget()
        hide.config(text='▲')
        close.pack(side='left', padx=(6, 0))
    else:
        text.pack(fill='both', expand=True)
        hide.config(text='▼')
        close.pack_forget()
    place()

sb, hide, close = button('Gönder'), button('▼'), button('✕')
close.pack_forget()  # yalnız gizliyken görünür
actions = {sb: send, hide: toggle, close: root.destroy}
ent.bind('<Return>', send)

pos = [int(SW * 0.62), int(SH * 0.92)]  # balonun (sol, alt) köşesi; yazı uzayınca yukarı büyür
size = [0, 0]  # kullanıcının verdiği genişlik/yükseklik; 0 = içeriğe göre
def place():
    body.config(wraplength=size[0] - 30 if size[0] else int(SW * 0.28))
    root.update_idletasks()
    w = size[0] or root.winfo_reqwidth()
    h = max(size[1] if text.winfo_manager() else 0, root.winfo_reqheight())
    root.geometry('%dx%d+%d+%d' % (w, h, pos[0], pos[1] - h))

def grab(e):
    drag.update(x=e.x_root, y=e.y_root, w=root.winfo_width(), h=root.winfo_height(), bottom=pos[1])
def stretch(e):
    size[0] = max(int(SW * 0.18), drag['w'] + e.x_root - drag['x'])
    size[1] = max(1, drag['h'] + e.y_root - drag['y'])
    root.update_idletasks()
    body.config(wraplength=size[0] - 30)
    root.update_idletasks()
    pos[1] = drag['bottom'] - drag['h'] + max(size[1], root.winfo_reqheight())  # üst kenar sabit
    place()

# her yerinden sürükle; sürüklemeden bırakılırsa tıklama sayılır
drag = {}
def down(e):
    drag.update(x=e.x_root, y=e.y_root, p=list(pos), moved=False)
def move(e):
    dx, dy = e.x_root - drag['x'], e.y_root - drag['y']
    if drag['moved'] or abs(dx) + abs(dy) > 5:
        drag['moved'] = True
        pos[:] = drag['p'][0] + dx, drag['p'][1] + dy
        place()
def up(e):
    if not drag['moved'] and e.widget in actions:
        actions[e.widget]()

def bind_drag(w):
    if w is grip:
        w.bind('<ButtonPress-1>', grab)
        w.bind('<B1-Motion>', stretch)
        return
    w.bind('<ButtonPress-1>', down, add='+')
    w.bind('<B1-Motion>', move, add='+')
    w.bind('<ButtonRelease-1>', up, add='+')
    if w is ent:
        w.bind('<B1-Motion>', lambda e: (move(e), 'break')[1])  # sürüklerken yazı seçilmesin
    for c in w.winfo_children():
        bind_drag(c)
bind_drag(box)

def confirm():
    global last_ok, target
    if time.time() - last_ok < 2:  # art arda basışları tek say
        return
    last_ok = time.time()
    write('[TEYIT] adımı yaptım')
    title.config(text='✔ Teyit alındı · Claude kontrol ediyor…')
    target = None
    mk.withdraw()  # ekran görüntüsünde halka altını örtmesin
last_ok = 0.0

# "buraya bas" işareti: şeffaf zemin üstünde atan turuncu halka
R = int(40 * K)
mk = tk.Toplevel(root)
mk.overrideredirect(True)
mk.attributes('-topmost', True, '-transparentcolor', '#010101', '-alpha', 0.8)
cv = tk.Canvas(mk, width=2 * R, height=2 * R, bg='#010101', highlightthickness=0)
cv.pack()
mk.withdraw()
target = None
last = None
t = 0

def poll():
    global last, target
    try:
        s = open(MSG, encoding='utf-8').read().strip()
    except OSError:
        s = last or ''
    if s != last:
        last = s
        if s == 'KAPAT':
            root.destroy(); return
        lines = s.split('\n')
        target = None
        rest = []
        for ln in lines[1:]:
            if ln.startswith('@'):
                try:
                    x, y = ln[1:].split(',')
                    target = (int(float(x) * K), int(float(y) * K))
                except ValueError:
                    pass
            else:
                rest.append(ln)
        title.config(text=lines[0])
        body.config(text='\n'.join(rest))
        place()
        if target:
            mk.geometry(f'{2 * R}x{2 * R}+{target[0] - R}+{target[1] - R}')
            mk.deiconify()
            h = hwnd(mk)
            U.SetWindowLongW(h, -20, U.GetWindowLongW(h, -20) | 0x80000 | 0x20 | 0x80 | 0x8000000)  # tıklama altına geçsin
            U.SetWindowPos(h, -1, target[0] - R, target[1] - R, 0, 0, 0x11)  # Tk geometry bazen konumu güncellemiyor
        else:
            mk.withdraw()
    topmost(rootH)
    if target:
        topmost(hwnd(mk))
    root.after(300, poll)

def pulse():
    global t
    t = (t + 1) % 20
    cv.delete('all')
    if target:
        r = R * (0.45 + 0.5 * t / 20)
        cv.create_oval(R - r, R - r, R + r, R + r, outline=ORANGE, width=max(3, int(3 * K)))
        cv.create_oval(R - 6, R - 6, R + 6, R + 6, fill=ORANGE, outline='#ffffff', width=2)
    root.after(50, pulse)

# Ctrl'e tek başına basıp bırakmak = teyit (Ctrl+V gibi kısayollar sayılmaz)
ks = {'down': False, 'other': False, 't0': 0.0, 'held': set()}
MODS = (0x10, 0x11, 0x12, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5)
def held_keys():
    return {k for k in range(0x08, 0xFF) if k not in MODS and U.GetAsyncKeyState(k) & 0x8000}
def ctrl_watch():
    if U.GetAsyncKeyState(0x11) & 0x8000:
        if not ks['down']:
            # Windows'ta "takılı" görünen tuşlar (ör. Numpad3) kısayol sayılmasın: sadece Ctrl'den sonra basılanlara bak
            ks.update(down=True, other=False, t0=time.time(), held=held_keys())
        elif held_keys() - ks['held']:
            ks['other'] = True
    elif ks['down']:
        ks['down'] = False
        if not ks['other'] and time.time() - ks['t0'] < 0.8:
            confirm()
    root.after(25, ctrl_watch)

place()
rootH = hwnd(root)
ctrl_watch()
poll()
pulse()
root.mainloop()
