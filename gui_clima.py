import os
import tempfile
from collections import defaultdict
from datetime import date, datetime, timedelta
from urllib.parse import quote

import requests
import tkinter as tk
from tkinter import messagebox

import app_settings

weather_icon_img = None
settings = app_settings.load_settings()

# Dimensões do card (Canvas)
CARD_W = 400
CARD_H = 188
RADIUS = 18

BG_APP = "#0d1117"
BG_CARD = "#2d333b"
BG_CARD_SHADOW = "#050608"
BG_INPUT = "#161b22"
BORDER_INPUT = "#30363d"
ACCENT = "#1f6feb"
ACCENT_HOVER = "#388bfd"
TEXT_MUTED = "#8b949e"
TEXT_BODY = "#adbac7"

DIAS_PT = ("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom")


def draw_rounded_rect(canvas, x1, y1, x2, y2, r, fill):
    r = min(r, (x2 - x1) // 2, (y2 - y1) // 2)
    pie = "pieslice"
    items = []
    items.append(
        canvas.create_arc(
            x1, y1, x1 + 2 * r, y1 + 2 * r,
            start=90, extent=90, fill=fill, outline=fill, style=pie,
        )
    )
    items.append(
        canvas.create_arc(
            x2 - 2 * r, y1, x2, y1 + 2 * r,
            start=0, extent=90, fill=fill, outline=fill, style=pie,
        )
    )
    items.append(
        canvas.create_arc(
            x2 - 2 * r, y2 - 2 * r, x2, y2,
            start=270, extent=90, fill=fill, outline=fill, style=pie,
        )
    )
    items.append(
        canvas.create_arc(
            x1, y2 - 2 * r, x1 + 2 * r, y2,
            start=180, extent=90, fill=fill, outline=fill, style=pie,
        )
    )
    items.append(
        canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=fill)
    )
    items.append(
        canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=fill)
    )
    return items


def build_card(canvas):
    canvas.delete("all")
    pad = 12
    x1, y1 = pad, pad
    x2, y2 = pad + CARD_W, pad + CARD_H

    sx, sy = 4, 5
    draw_rounded_rect(
        canvas, x1 + sx, y1 + sy, x2 + sx, y2 + sy, RADIUS, fill=BG_CARD_SHADOW,
    )
    draw_rounded_rect(canvas, x1, y1, x2, y2, RADIUS, fill=BG_CARD)
    inner = tk.Frame(canvas, bg=BG_CARD)
    iw = (x2 - x1) - 2 * RADIUS
    ih = (y2 - y1) - 2 * RADIUS
    cx = x1 + RADIUS + iw / 2
    cy = y1 + RADIUS + ih / 2
    canvas.create_window(cx, cy, window=inner, width=iw, height=ih, anchor="center")
    return inner


def _reload_settings():
    global settings
    settings = app_settings.load_settings()


def _suffix_temp():
    return "°C" if settings["units"] == "metric" else "°F"


def _nome_dia_uf(d: date) -> str:
    hoje = date.today()
    if d == hoje:
        return "Hoje"
    if d == hoje + timedelta(days=1):
        return "Amanhã"
    return DIAS_PT[d.weekday()]


def previsao_agrupada_por_dia(forecast_json: dict):
    """Até 5 dias (calendário), min/máx e descrição representativa."""
    por_dia = defaultdict(list)
    for item in forecast_json.get("list", []):
        dt = datetime.fromtimestamp(item["dt"])
        por_dia[dt.date()].append(item)

    linhas = []
    for d in sorted(por_dia.keys())[:5]:
        blocos = por_dia[d]
        temps = []
        for it in blocos:
            m = it["main"]
            temps.append(m["temp"])
            temps.append(m.get("temp_min", m["temp"]))
            temps.append(m.get("temp_max", m["temp"]))
        tmin = round(min(temps))
        tmax = round(max(temps))
        meio = blocos[len(blocos) // 2]
        desc = meio["weather"][0]["description"].capitalize()
        linhas.append((_nome_dia_uf(d), tmin, tmax, desc))
    return linhas


def _limpar_previsao_ui():
    for w in forecast_rows.winfo_children():
        w.destroy()


def _preencher_previsao_ui(linhas):
    _limpar_previsao_ui()
    suf = _suffix_temp()
    for nome, tmin, tmax, desc in linhas:
        row = tk.Frame(forecast_rows, bg=BG_INPUT)
        row.pack(fill="x", pady=3)
        tk.Label(
            row,
            text=nome,
            bg=BG_INPUT,
            fg="#f0f6fc",
            font=("Segoe UI", 10, "bold"),
            width=8,
            anchor="w",
        ).pack(side="left", padx=(10, 6))
        tk.Label(
            row,
            text=f"{tmin}{suf} · {tmax}{suf}",
            bg=BG_INPUT,
            fg="#ffffff",
            font=("Segoe UI", 10),
            anchor="w",
        ).pack(side="left", padx=(0, 8))
        tk.Label(
            row,
            text=desc,
            bg=BG_INPUT,
            fg=TEXT_BODY,
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))


def buscar_clima():
    global weather_icon_img, settings

    _reload_settings()
    cidade = entry_cidade.get().strip()
    if not cidade:
        messagebox.showwarning("Atenção", "Digite o nome de uma cidade.")
        return

    chave = app_settings.effective_api_key(settings)
    if not chave:
        messagebox.showwarning(
            "Chave da API",
            "Configure sua chave da OpenWeather em Configuração → API e unidades.\n\n"
            "Cadastro gratuito em openweathermap.org.",
        )
        abrir_configuracoes()
        return

    units = settings["units"]
    q = quote(cidade)
    url_atual = (
        "https://api.openweathermap.org/data/2.5/weather"
        f"?q={q}&appid={chave}&units={units}&lang=pt_br"
    )
    url_previsao = (
        "https://api.openweathermap.org/data/2.5/forecast"
        f"?q={q}&appid={chave}&units={units}&lang=pt_br"
    )
    suf = _suffix_temp()

    try:
        r_now = requests.get(url_atual, timeout=12)
        r_now.raise_for_status()
        dados = r_now.json()

        prev = None
        try:
            r_fc = requests.get(url_previsao, timeout=12)
            r_fc.raise_for_status()
            prev = r_fc.json()
        except requests.RequestException:
            pass

        temperatura = round(dados["main"]["temp"])
        nome_cidade = dados.get("name", cidade)
        descricao = dados["weather"][0]["description"].capitalize()
        icone = dados["weather"][0]["icon"]

        url_icone = f"https://openweathermap.org/img/wn/{icone}@2x.png"
        resposta_icone = requests.get(url_icone, timeout=12)
        resposta_icone.raise_for_status()

        fd, path = tempfile.mkstemp(suffix=".png")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(resposta_icone.content)
            weather_icon_img = tk.PhotoImage(file=path)
            while weather_icon_img.width() > 92:
                weather_icon_img = weather_icon_img.subsample(2, 2)
        finally:
            try:
                os.unlink(path)
            except OSError:
                pass

        label_icone.config(image=weather_icon_img, text="")
        label_temperatura.config(text=f"{temperatura}{suf}")
        label_descricao.config(text=descricao)
        label_nome_cidade.config(text=nome_cidade)
        label_horario.config(text=datetime.now().strftime("%H:%M"))
        frame_card.pack(pady=(12, 8))

        atual = app_settings.load_settings()
        app_settings.save_settings(atual["api_key"], nome_cidade, units)
        _reload_settings()

        if prev:
            linhas = previsao_agrupada_por_dia(prev)
            if linhas:
                _preencher_previsao_ui(linhas)
            else:
                _limpar_previsao_ui()
        else:
            _limpar_previsao_ui()
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 401:
            messagebox.showerror(
                "API",
                "Chave da API inválida ou não ativada.\n"
                "Confira em openweathermap.org (pode levar algumas horas após o cadastro).",
            )
        else:
            messagebox.showerror("Erro", "Cidade não encontrada ou erro na API.")
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro: {e}")


def mostrar_sobre():
    messagebox.showinfo(
        "Sobre o Clima App",
        "Clima App — consulta ao tempo e previsão em até 5 dias.\n\n"
        "Dados meteorológicos: © OpenWeather\n"
        "openweathermap.org",
    )


def abrir_configuracoes():
    _reload_settings()
    win = tk.Toplevel(root)
    win.title("API e unidades")
    win.configure(bg=BG_APP)
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()

    tk.Label(
        win,
        text="Chave OpenWeather (API Key)",
        bg=BG_APP,
        fg="#f0f6fc",
        font=("Segoe UI", 11, "bold"),
    ).pack(anchor="w", padx=20, pady=(16, 6))
    tk.Label(
        win,
        text="Grátis em openweathermap.org — ou use a variável OPENWEATHER_API_KEY",
        bg=BG_APP,
        fg=TEXT_MUTED,
        font=("Segoe UI", 8),
        wraplength=400,
        justify="left",
    ).pack(anchor="w", padx=20)

    ent = tk.Entry(
        win,
        show="•",
        font=("Consolas", 10),
        bg=BG_INPUT,
        fg="#f0f6fc",
        insertbackground="#58a6ff",
        width=44,
        relief=tk.FLAT,
        highlightthickness=1,
        highlightbackground=BORDER_INPUT,
        highlightcolor=ACCENT,
    )
    ent.pack(padx=20, pady=10, fill="x")
    ent.insert(0, settings["api_key"])

    tk.Label(
        win,
        text="Unidades",
        bg=BG_APP,
        fg="#f0f6fc",
        font=("Segoe UI", 10, "bold"),
    ).pack(anchor="w", padx=20, pady=(8, 4))

    var_u = tk.StringVar(value=settings["units"])
    fr_u = tk.Frame(win, bg=BG_APP)
    fr_u.pack(anchor="w", padx=20)
    tk.Radiobutton(
        fr_u,
        text="Celsius (°C)",
        variable=var_u,
        value="metric",
        bg=BG_APP,
        fg="#f0f6fc",
        selectcolor=BG_INPUT,
        activebackground=BG_APP,
        activeforeground="#f0f6fc",
        font=("Segoe UI", 9),
    ).pack(anchor="w")
    tk.Radiobutton(
        fr_u,
        text="Fahrenheit (°F)",
        variable=var_u,
        value="imperial",
        bg=BG_APP,
        fg="#f0f6fc",
        selectcolor=BG_INPUT,
        activebackground=BG_APP,
        activeforeground="#f0f6fc",
        font=("Segoe UI", 9),
    ).pack(anchor="w")

    def salvar():
        global settings
        app_settings.save_settings(
            ent.get(),
            settings["last_city"],
            var_u.get(),
        )
        _reload_settings()
        win.destroy()
        messagebox.showinfo("Configuração", "Preferências salvas.")

    btn = tk.Button(
        win,
        text="Salvar",
        command=salvar,
        bg=ACCENT,
        fg="white",
        font=("Segoe UI", 9, "bold"),
        padx=20,
        pady=6,
        bd=0,
        relief=tk.FLAT,
        cursor="hand2",
    )
    btn.pack(pady=16)

    win.geometry("460x320")


root = tk.Tk()
root.title("Clima App")
root.geometry("500x620")
root.configure(bg=BG_APP)
root.resizable(False, False)

menubar = tk.Menu(root)
root.config(menu=menubar)
menu_conf = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="Configuração", menu=menu_conf)
menu_conf.add_command(label="API e unidades…", command=abrir_configuracoes)
menu_help = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="Ajuda", menu=menu_help)
menu_help.add_command(label="Sobre…", command=mostrar_sobre)

header = tk.Frame(root, bg=BG_APP)
header.pack(pady=(18, 6))
label_cidade = tk.Label(
    header,
    text="Digite o nome da cidade",
    bg=BG_APP,
    fg="#f0f6fc",
    font=("Segoe UI", 13, "bold"),
)
label_cidade.pack()
hint = tk.Label(
    header,
    text="Tempo agora e previsão em até 5 dias",
    bg=BG_APP,
    fg=TEXT_MUTED,
    font=("Segoe UI", 9),
)
hint.pack(pady=(4, 0))

entry_wrap = tk.Frame(root, bg=BG_APP)
entry_wrap.pack(pady=(14, 8), padx=36, fill="x")
entry_cidade = tk.Entry(
    entry_wrap,
    font=("Segoe UI", 12),
    justify="center",
    bg=BG_INPUT,
    fg="#f0f6fc",
    insertbackground="#58a6ff",
    relief=tk.FLAT,
    bd=0,
    highlightthickness=1,
    highlightbackground=BORDER_INPUT,
    highlightcolor=ACCENT,
)
entry_cidade.pack(fill="x", ipady=10, ipadx=8)
entry_cidade.bind("<Return>", lambda _e: buscar_clima())

botao_buscar = tk.Button(
    root,
    text="Buscar clima",
    command=buscar_clima,
    bg=ACCENT,
    fg="white",
    font=("Segoe UI", 10, "bold"),
    activebackground=ACCENT_HOVER,
    activeforeground="white",
    padx=28,
    pady=10,
    bd=0,
    relief=tk.FLAT,
    cursor="hand2",
)
botao_buscar.pack(pady=(4, 6))


def _btn_hover(_e):
    botao_buscar.config(bg=ACCENT_HOVER)


def _btn_leave(_e):
    botao_buscar.config(bg=ACCENT)


botao_buscar.bind("<Enter>", _btn_hover)
botao_buscar.bind("<Leave>", _btn_leave)

PAD = 12
canvas_w = PAD + CARD_W + PAD
canvas_h = PAD + CARD_H + PAD
card_canvas = tk.Canvas(
    root,
    width=canvas_w,
    height=canvas_h,
    bg=BG_APP,
    highlightthickness=0,
    bd=0,
)

inner_card = build_card(card_canvas)
inner_card.columnconfigure(1, weight=1)

label_icone = tk.Label(inner_card, bg=BG_CARD)
label_icone.grid(row=0, column=0, rowspan=4, padx=(4, 12), pady=(4, 4), sticky="nw")

right = tk.Frame(inner_card, bg=BG_CARD)
right.grid(row=0, column=1, rowspan=4, sticky="nsew")
right.columnconfigure(0, weight=1)

label_nome_cidade = tk.Label(
    right,
    text="",
    bg=BG_CARD,
    fg="#f0f6fc",
    font=("Segoe UI", 12, "bold"),
    anchor="w",
)
label_nome_cidade.grid(row=0, column=0, sticky="w", pady=(0, 2))

label_temperatura = tk.Label(
    right,
    text="--°",
    bg=BG_CARD,
    fg="#ffffff",
    font=("Segoe UI", 32, "bold"),
    anchor="w",
)
label_temperatura.grid(row=1, column=0, sticky="w", pady=(4, 4))

label_descricao = tk.Label(
    right,
    text="",
    bg=BG_CARD,
    fg=TEXT_BODY,
    font=("Segoe UI", 12),
    anchor="w",
    justify="left",
    wraplength=240,
)
label_descricao.grid(row=2, column=0, sticky="ew", pady=(0, 6))

label_horario = tk.Label(
    right,
    text="",
    bg=BG_CARD,
    fg=TEXT_MUTED,
    font=("Segoe UI", 9),
)
label_horario.grid(row=3, column=0, sticky="e", pady=(4, 0))

frame_card = card_canvas

# Bloco previsão
forecast_block = tk.Frame(root, bg=BG_APP)
forecast_block.pack(fill="both", expand=True, padx=20, pady=(0, 8))
tk.Label(
    forecast_block,
    text="Próximos dias",
    bg=BG_APP,
    fg="#f0f6fc",
    font=("Segoe UI", 11, "bold"),
    anchor="w",
).pack(anchor="w", pady=(0, 6))

forecast_rows = tk.Frame(forecast_block, bg=BG_APP)
forecast_rows.pack(fill="both", expand=True)

footer = tk.Label(
    root,
    text="Dados: OpenWeather · Configure a API em Configuração",
    bg=BG_APP,
    fg=TEXT_MUTED,
    font=("Segoe UI", 8),
)
footer.pack(side="bottom", pady=(4, 10))

# Restaurar última busca (se houver chave e cidade)
_reload_settings()
if settings["last_city"] and app_settings.effective_api_key(settings):
    entry_cidade.insert(0, settings["last_city"])
    root.after(120, buscar_clima)

root.mainloop()
