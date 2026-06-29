import cv2
import numpy as np
import mss
import time
import keyboard
import threading
import tkinter as tk
import pyautogui
import json
import os

# --- VARIÁVEIS GLOBAIS ---
ARQUIVO_CONFIG = 'config_gems.json'
bot_ativo = False
IMAGEM_ALVO = 'alvo_gem2.png'

# Áreas Delimitadas
area_busca_gem = None
coord_collect = (0, 0)
coord_refresh = (0, 0)
coord_boost = (0, 0)
x_botao_start = 0

# --- FUNÇÕES DE INTERFACE (HUD) ---
def log_terminal(texto):
    """Insere texto no terminal da interface e rola para baixo"""
    text_log.config(state=tk.NORMAL)
    text_log.insert(tk.END, texto + "\n")
    text_log.see(tk.END)
    text_log.config(state=tk.DISABLED)

def desenhar_previews():
    try:
        x, y, w, h = int(entry_gx.get()), int(entry_gy.get()), int(entry_gw.get()), int(entry_gh.get())
        janela_area_gem.geometry(f"{w}x{h}+{x}+{y}")
    except ValueError:
        pass

def atualizar_mouse():
    """Rastreador de mouse em tempo real para o HUD"""
    if root.winfo_exists():
        x, y = pyautogui.position()
        lbl_mouse.config(text=f"Mouse: X={x:04d} | Y={y:04d}")
        root.after(50, atualizar_mouse)

# --- SAVE / LOAD ---
def salvar_config():
    dados = {
        "botoes": [entry_cx.get(), entry_cy.get(), entry_rx.get(), entry_ry.get(), entry_bx.get(), entry_by.get()],
        "busca": [entry_gx.get(), entry_gy.get(), entry_gw.get(), entry_gh.get()],
        "start": [entry_sx.get()],
        "parametros": [entry_t_refresh.get(), entry_conf.get()]
    }
    with open(ARQUIVO_CONFIG, 'w') as f:
        json.dump(dados, f)
    log_terminal("[+] Config. salva!")

def carregar_config():
    if os.path.exists(ARQUIVO_CONFIG):
        with open(ARQUIVO_CONFIG, 'r') as f:
            dados = json.load(f)
            for entry, val in zip([entry_cx, entry_cy, entry_rx, entry_ry, entry_bx, entry_by], dados.get("botoes", [])):
                entry.delete(0, tk.END); entry.insert(0, val)
            for entry, val in zip([entry_gx, entry_gy, entry_gw, entry_gh], dados.get("busca", [])):
                entry.delete(0, tk.END); entry.insert(0, val)
            for entry, val in zip([entry_sx], dados.get("start", [])):
                entry.delete(0, tk.END); entry.insert(0, val)
            for entry, val in zip([entry_t_refresh, entry_conf], dados.get("parametros", [])):
                entry.delete(0, tk.END); entry.insert(0, val)
        log_terminal("[+] Config. carregada.")
        desenhar_previews()

def atualizar_tudo():
    global area_busca_gem, coord_collect, coord_refresh, coord_boost, x_botao_start
    try:
        coord_collect = (int(entry_cx.get()), int(entry_cy.get()))
        coord_refresh = (int(entry_rx.get()), int(entry_ry.get()))
        coord_boost = (int(entry_bx.get()), int(entry_by.get()))
        
        area_busca_gem = {"left": int(entry_gx.get()), "top": int(entry_gy.get()), "width": int(entry_gw.get()), "height": int(entry_gh.get())}
        x_botao_start = int(entry_sx.get())
        
        salvar_config()
        desenhar_previews()
        log_terminal("[+] Cérebro Atualizado!")
    except ValueError:
        log_terminal("[-] Erro: Valores inválidos.")

def toggle_bot():
    global bot_ativo
    if not area_busca_gem:
        log_terminal("[-] Atualize as vars primeiro!")
        return
    bot_ativo = not bot_ativo
    if bot_ativo:
        lbl_status.config(text="STATUS: ATIVADO", fg="#00FF00")
    else:
        lbl_status.config(text="STATUS: PAUSADO", fg="#FF0000")

# --- A MÃO DO ROBÔ ---
def clique_firme(x, y):
    pyautogui.moveTo(x, y)
    pyautogui.mouseDown()
    time.sleep(0.1)
    pyautogui.mouseUp()

# --- O CÉREBRO DO ROBÔ ---
def rotina_principal():
    global bot_ativo
    
    img_template = cv2.imread(IMAGEM_ALVO, cv2.IMREAD_GRAYSCALE)
    if img_template is None:
        print(f"ERRO CRÍTICO: {IMAGEM_ALVO} não encontrada!")
        return

    with mss.mss() as sct:
        while True:
            if not bot_ativo:
                time.sleep(0.1)
                continue

            try:
                # PASSO 1: Collect
                log_terminal("> Coletando...")
                clique_firme(coord_collect[0], coord_collect[1])
                time.sleep(0.2)
                
                # PASSO 2: Refresh
                log_terminal("> Atualizando trades...")
                clique_firme(coord_refresh[0], coord_refresh[1])
                
                # PASSO 3: Espera o Refresh rodar
                tempo_espera = float(entry_t_refresh.get())
                time.sleep(tempo_espera)
                
                # PASSO 4: Escaneia Gemas
                confianca = float(entry_conf.get())
                log_terminal("> Buscando Gemas...")
                
                img_busca = sct.grab(area_busca_gem)
                gray_busca = cv2.cvtColor(np.array(img_busca), cv2.COLOR_BGRA2GRAY)
                
                res = cv2.matchTemplate(gray_busca, img_template, cv2.TM_CCOEFF_NORMED)
                locais = np.where(res >= confianca)
                
                encontrados = []
                for pt in zip(*locais[::-1]): 
                    encontrados.append((pt[1], res[pt[1], pt[0]])) 
                
                # Limpa duplicatas (raio de 20px no eixo Y)
                unicos_y = []
                for y, conf in encontrados:
                    if not any(abs(y - uy[0]) < 20 for uy in unicos_y):
                        unicos_y.append((y, conf))
                
                # PASSO 5: Clica (Se botão estiver ativo!)
                for y_local, conf in unicos_y:
                    y_absoluto = area_busca_gem["top"] + y_local + (img_template.shape[0] // 2)
                    
                    # Checagem de Atividade do Botão de Start
                    area_botao = {"top": y_absoluto - 5, "left": x_botao_start - 5, "width": 10, "height": 10}
                    img_btn = sct.grab(area_botao)
                    gray_btn = cv2.cvtColor(np.array(img_btn), cv2.COLOR_BGRA2GRAY)
                    brilho = int(np.mean(gray_btn))
                    
                    # O Teste de Luz
                    if brilho > 150: 
                        log_terminal(f"  [+] Gema (Conf:{conf:.2f}) -> ATIVO.")
                        clique_firme(x_botao_start, y_absoluto)
                        time.sleep(0.15)
                    else:
                        log_terminal(f"  [-] Gema (Conf:{conf:.2f}) -> ESMAECIDO.")
                
                if not unicos_y:
                    log_terminal("  [-] Nenhuma gema encontrada.")
                
                # PASSO 6: Boost!
                log_terminal("> Acionando Boost...")
                clique_firme(coord_boost[0], coord_boost[1])
                time.sleep(0.3)
                
            except Exception as e:
                log_terminal(f"ERRO: {e}")
                time.sleep(1)

# ==========================================
# --- SIDEBAR GUI (A Janela Comprida) ---
# ==========================================
root = tk.Tk()
root.title("Gems Bot V2")
root.attributes('-topmost', True)
root.geometry("220x820+10+10") 
root.configure(bg="#222222")
bg_c = "#222222"
fg_c = "white"

# STATUS
lbl_status = tk.Label(root, text="STATUS: PAUSADO", fg="#FF0000", bg=bg_c, font=("Consolas", 12, "bold"))
lbl_status.pack(pady=(10, 0))

# RASTREADOR DE MOUSE
lbl_mouse = tk.Label(root, text="Mouse: X=0000 | Y=0000", fg="#00FFFF", bg=bg_c, font=("Consolas", 10, "bold"))
lbl_mouse.pack(pady=(0, 10))

def criar_bloco_xy(master, titulo):
    frame = tk.Frame(master, bg=bg_c)
    frame.pack(fill=tk.X, pady=2)
    tk.Label(frame, text=titulo, bg=bg_c, fg="#AAAAAA", font=("Arial", 8, "bold")).pack(anchor="w", padx=10)
    linha = tk.Frame(frame, bg=bg_c)
    linha.pack(fill=tk.X, padx=10)
    tk.Label(linha, text="X:", bg=bg_c, fg=fg_c).pack(side=tk.LEFT)
    e_x = tk.Entry(linha, width=5); e_x.pack(side=tk.LEFT, padx=(0,10))
    tk.Label(linha, text="Y:", bg=bg_c, fg=fg_c).pack(side=tk.LEFT)
    e_y = tk.Entry(linha, width=5); e_y.pack(side=tk.LEFT)
    return e_x, e_y

tk.Label(root, text="--- BOTÕES DE FLUXO ---", bg=bg_c, fg="#00FFFF", font=("Arial", 9, "bold")).pack(pady=(10,0))
entry_cx, entry_cy = criar_bloco_xy(root, "1. Collect:")
entry_rx, entry_ry = criar_bloco_xy(root, "2. Refresh:")
entry_bx, entry_by = criar_bloco_xy(root, "3. Boost:")

tk.Label(root, text="--- BUSCA (Gemas) ---", bg=bg_c, fg="#00FFFF", font=("Arial", 9, "bold")).pack(pady=(15,0))
frame_busca = tk.Frame(root, bg=bg_c); frame_busca.pack(fill=tk.X, padx=10)
tk.Label(frame_busca, text="X:", bg=bg_c, fg=fg_c).grid(row=0, column=0)
entry_gx = tk.Entry(frame_busca, width=5); entry_gx.grid(row=0, column=1)
tk.Label(frame_busca, text="Y:", bg=bg_c, fg=fg_c).grid(row=0, column=2)
entry_gy = tk.Entry(frame_busca, width=5); entry_gy.grid(row=0, column=3)
tk.Label(frame_busca, text="W:", bg=bg_c, fg=fg_c).grid(row=1, column=0)
entry_gw = tk.Entry(frame_busca, width=5); entry_gw.grid(row=1, column=1)
tk.Label(frame_busca, text="H:", bg=bg_c, fg=fg_c).grid(row=1, column=2)
entry_gh = tk.Entry(frame_busca, width=5); entry_gh.grid(row=1, column=3)

tk.Label(root, text="--- BOTAO START ---", bg=bg_c, fg="#00FFFF", font=("Arial", 9, "bold")).pack(pady=(15,0))
f_start = tk.Frame(root, bg=bg_c); f_start.pack(fill=tk.X, padx=10)
tk.Label(f_start, text="Alinhamento X:", bg=bg_c, fg=fg_c).pack(side=tk.LEFT)
entry_sx = tk.Entry(f_start, width=5); entry_sx.pack(side=tk.LEFT)

tk.Label(root, text="--- PARÂMETROS ---", bg=bg_c, fg="#00FFFF", font=("Arial", 9, "bold")).pack(pady=(15,0))
f_param = tk.Frame(root, bg=bg_c); f_param.pack(fill=tk.X, padx=10)
tk.Label(f_param, text="Espera Refresh(s):", bg=bg_c, fg=fg_c).grid(row=0, column=0, sticky="w")
entry_t_refresh = tk.Entry(f_param, width=5); entry_t_refresh.grid(row=0, column=1)
tk.Label(f_param, text="Confiança:", bg=bg_c, fg=fg_c).grid(row=1, column=0, sticky="w")
entry_conf = tk.Entry(f_param, width=5); entry_conf.grid(row=1, column=1)

entry_cx.insert(0, "1050"); entry_cy.insert(0, "580")
entry_rx.insert(0, "400"); entry_ry.insert(0, "575")
entry_bx.insert(0, "850"); entry_by.insert(0, "575")
entry_gx.insert(0, "290"); entry_gy.insert(0, "165")
entry_gw.insert(0, "55"); entry_gh.insert(0, "360")
entry_sx.insert(0, "1050")
entry_t_refresh.insert(0, "0.5"); entry_conf.insert(0, "0.61")

tk.Button(root, text="Salvar e Atualizar Cérebro", command=atualizar_tudo, bg="#444444", fg="white", font=("Arial", 9, "bold")).pack(pady=15, fill=tk.X, padx=10)

tk.Label(root, text="--- LOG DO SISTEMA ---", bg=bg_c, fg="#AAAAAA", font=("Arial", 8, "bold")).pack()
text_log = tk.Text(root, height=12, bg="black", fg="#00FF00", font=("Consolas", 8), state=tk.DISABLED)
text_log.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

tk.Label(root, text="[F9] Ligar | [F10] Sair", bg=bg_c, fg="#AAAAAA", font=("Arial", 8)).pack(side=tk.BOTTOM, pady=5)

janela_area_gem = tk.Toplevel(root)
janela_area_gem.overrideredirect(True)
janela_area_gem.attributes('-topmost', True)
janela_area_gem.attributes('-transparentcolor', 'black')
janela_area_gem.geometry("0x0+0+0")
tk.Canvas(janela_area_gem, bg='black', highlightthickness=3, highlightbackground='red').pack(fill=tk.BOTH, expand=True)

carregar_config()
atualizar_mouse() # Inicia o loop do rastreador

keyboard.add_hotkey('f9', toggle_bot)
keyboard.add_hotkey('f10', lambda: root.destroy())

threading.Thread(target=rotina_principal, daemon=True).start()
root.mainloop()