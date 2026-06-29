import pyautogui
import keyboard
import time
import random
import threading
import tkinter as tk
from tkinter import messagebox

# --- VARIÁVEIS GLOBAIS ---
estado_bot = "PARADO" # Pode ser "PARADO", "RODANDO" ou "PREVIEW"

# Listas para guardar as referências dos campos de texto (Entry)
entries_abas = []
entries_enemies = []
entry_transcend = None

def obter_coordenadas():
    """Lê todos os campos de texto e converte para listas de coordenadas (X, Y)"""
    try:
        coord_abas = [(int(x.get()), int(y.get())) for x, y in entries_abas]
        coord_enemies = [(int(x.get()), int(y.get())) for x, y in entries_enemies]
        coord_transcend = (int(entry_transcend[0].get()), int(entry_transcend[1].get()))
        return coord_abas, coord_enemies, coord_transcend
    except ValueError:
        return None, None, None

def clique_duplo_seguro(x, y):
    """Move para a coordenada e dá 2 cliques firmes com 0.5s de intervalo"""
    pyautogui.moveTo(x, y)
    
    # Primeiro clique
    pyautogui.mouseDown()
    time.sleep(0.1)
    pyautogui.mouseUp()
    
    # Pausa de garantia entre os cliques
    time.sleep(0.5)
    
    # Segundo clique
    pyautogui.mouseDown()
    time.sleep(0.1)
    pyautogui.mouseUp()

def delay_longo():
    """Gera um timing de espera entre 1 e 4 segundos"""
    time.sleep(random.uniform(1.0, 4.0))

def checar_pausa():
    """Verifica se o bot foi pausado pelo usuário para interromper o ciclo imediatamente"""
    return estado_bot != "RODANDO"

def rotina_do_bot():
    """A rotina principal e de preview que roda na thread separada"""
    global estado_bot
    while True:
        if estado_bot in ["RODANDO", "PREVIEW"]:
            coord_abas, coord_enemies, coord_transcend = obter_coordenadas()
            
            if not coord_abas:
                print("[-] ERRO: Preencha todas as coordenadas com números válidos!")
                estado_bot = "PARADO"
                lbl_status.config(text="STATUS: ERRO NAS COORDENADAS", fg="#FF0000")
                time.sleep(1)
                continue

            eh_preview = (estado_bot == "PREVIEW")
            
            print(f"\n{'='*10} INICIANDO {'PREVIEW' if eh_preview else 'CICLO'} {'='*10}")
            
            for i, aba in enumerate(coord_abas):
                if checar_pausa() and not eh_preview: break
                
                print(f"-> Indo para Aba {i+1} {aba}")
                if eh_preview:
                    pyautogui.moveTo(aba[0], aba[1], duration=0.5)
                    time.sleep(1) # Pausa rápida no preview só para você ver
                else:
                    clique_duplo_seguro(aba[0], aba[1])
                    delay_longo()

                for j, enemy in enumerate(coord_enemies):
                    if checar_pausa() and not eh_preview: break
                    
                    print(f"   -> Clicando no Enemy {j+1} {enemy}")
                    if eh_preview:
                        pyautogui.moveTo(enemy[0], enemy[1], duration=0.5)
                        time.sleep(1)
                    else:
                        clique_duplo_seguro(enemy[0], enemy[1])
                        delay_longo()

                    if checar_pausa() and not eh_preview: break
                    
                    print(f"   -> Clicando em Transcend {coord_transcend}")
                    if eh_preview:
                        pyautogui.moveTo(coord_transcend[0], coord_transcend[1], duration=0.5)
                        time.sleep(1)
                    else:
                        clique_duplo_seguro(coord_transcend[0], coord_transcend[1])
                        delay_longo()

            if eh_preview:
                print(f"{'='*10} FIM DO PREVIEW {'='*10}")
                estado_bot = "PARADO"
                lbl_status.config(text="STATUS: PAUSADO", fg="#FF0000")
        else:
            time.sleep(0.1)

# --- FUNÇÕES DE CONTROLE ---
def iniciar_pausar():
    global estado_bot
    if estado_bot == "RODANDO":
        estado_bot = "PARADO"
        lbl_status.config(text="STATUS: PAUSADO", fg="#FF0000")
        print("[-] Bot Pausado!")
    else:
        estado_bot = "RODANDO"
        lbl_status.config(text="STATUS: ATIVADO", fg="#00FF00")
        print("[+] Bot Iniciado!")

def rodar_preview():
    global estado_bot
    if estado_bot == "PARADO":
        estado_bot = "PREVIEW"
        lbl_status.config(text="STATUS: PREVIEW...", fg="#FFA500") # Laranja

# --- INTERFACE GRÁFICA ---

def atualizar_mouse():
    """Atualiza a label com a posição X, Y do mouse em tempo real"""
    x, y = pyautogui.position()
    lbl_mouse.config(text=f"Mouse Atual: X={x:04d} | Y={y:04d}")
    # Chama essa mesma função novamente em 50 milissegundos
    if root.winfo_exists():
        root.after(50, atualizar_mouse)

def abrir_configuracao(n_abas, n_enemies):
    """Monta a janela principal baseada na quantidade escolhida"""
    janela_setup.destroy() # Fecha a janelinha de perguntas
    
    global root, lbl_status, lbl_mouse, entry_transcend
    root = tk.Tk()
    root.title("Bot Leaf Blower - Cego")
    root.attributes('-topmost', True)
    root.geometry("+10+10")
    root.configure(bg="#222222")
    
    style_bg = "#222222"
    style_fg = "white"

    lbl_status = tk.Label(root, text="STATUS: PAUSADO", fg="#FF0000", bg=style_bg, font=("Consolas", 12, "bold"))
    lbl_status.grid(row=0, column=0, columnspan=4, pady=10)

    # Rastreador de Mouse
    lbl_mouse = tk.Label(root, text="Mouse Atual: X=0000 | Y=0000", fg="#00FFFF", bg=style_bg, font=("Consolas", 11, "bold"))
    lbl_mouse.grid(row=1, column=0, columnspan=4, pady=5)

    linha_atual = 2

    # --- SESSÃO DAS ABAS ---
    tk.Label(root, text="--- ABAS (X, Y) ---", bg=style_bg, fg="#AAAAAA").grid(row=linha_atual, column=0, columnspan=4, pady=5)
    linha_atual += 1
    
    for i in range(n_abas):
        tk.Label(root, text=f"Aba {i+1}:", bg=style_bg, fg=style_fg).grid(row=linha_atual, column=0, sticky="e")
        ent_x = tk.Entry(root, width=6)
        ent_y = tk.Entry(root, width=6)
        ent_x.grid(row=linha_atual, column=1, padx=2)
        ent_y.grid(row=linha_atual, column=2, padx=2)
        entries_abas.append((ent_x, ent_y))
        linha_atual += 1

    # --- SESSÃO DOS ENEMIES ---
    tk.Label(root, text="--- ENEMIES (X, Y) ---", bg=style_bg, fg="#AAAAAA").grid(row=linha_atual, column=0, columnspan=4, pady=5)
    linha_atual += 1

    for i in range(n_enemies):
        tk.Label(root, text=f"Enemy {i+1}:", bg=style_bg, fg=style_fg).grid(row=linha_atual, column=0, sticky="e")
        ent_x = tk.Entry(root, width=6)
        ent_y = tk.Entry(root, width=6)
        ent_x.grid(row=linha_atual, column=1, padx=2)
        ent_y.grid(row=linha_atual, column=2, padx=2)
        entries_enemies.append((ent_x, ent_y))
        linha_atual += 1

    # --- SESSÃO DO TRANSCEND ---
    tk.Label(root, text="--- TRANSCEND (X, Y) ---", bg=style_bg, fg="#AAAAAA").grid(row=linha_atual, column=0, columnspan=4, pady=5)
    linha_atual += 1
    
    tk.Label(root, text="Botão:", bg=style_bg, fg=style_fg).grid(row=linha_atual, column=0, sticky="e")
    ent_trans_x = tk.Entry(root, width=6)
    ent_trans_y = tk.Entry(root, width=6)
    ent_trans_x.grid(row=linha_atual, column=1, padx=2)
    ent_trans_y.grid(row=linha_atual, column=2, padx=2)
    entry_transcend = (ent_trans_x, ent_trans_y)
    linha_atual += 1

    # --- BOTÕES DE CONTROLE ---
    btn_preview = tk.Button(root, text="PREVIEW (F8)", command=rodar_preview, bg="#444444", fg="white", cursor="hand2")
    btn_preview.grid(row=linha_atual, column=0, columnspan=4, pady=10, ipadx=10)
    linha_atual += 1

    tk.Label(root, text="[F8] Preview | [F9] Iniciar/Pausar | [F10] Fechar", bg=style_bg, fg="#AAAAAA", font=("Arial", 8)).grid(row=linha_atual, column=0, columnspan=4, pady=5)

    # Inicia a thread do Bot e o loop do mouse
    threading.Thread(target=rotina_do_bot, daemon=True).start()
    atualizar_mouse()

    # Atalhos Globais
    keyboard.add_hotkey('f8', rodar_preview)
    keyboard.add_hotkey('f9', iniciar_pausar)
    keyboard.add_hotkey('f10', lambda: root.destroy())

    root.mainloop()

# --- JANELA INICIAL DE SETUP ---
def iniciar_setup():
    try:
        abas = int(entry_setup_abas.get())
        enemies = int(entry_setup_enemies.get())
        if abas <= 0 or enemies <= 0:
            messagebox.showerror("Erro", "Os valores precisam ser maiores que zero.")
            return
        abrir_configuracao(abas, enemies)
    except ValueError:
        messagebox.showerror("Erro", "Por favor, digite apenas números inteiros.")

janela_setup = tk.Tk()
janela_setup.title("Setup Inicial")
janela_setup.attributes('-topmost', True)
janela_setup.geometry("+10+10")
janela_setup.configure(bg="#222222")

style_bg = "#222222"
style_fg = "white"

tk.Label(janela_setup, text="Quantas Abas?", bg=style_bg, fg=style_fg, font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10)
entry_setup_abas = tk.Entry(janela_setup, width=5)
entry_setup_abas.grid(row=0, column=1, padx=10)
entry_setup_abas.insert(0, "6") # Padrão: 6 abas

tk.Label(janela_setup, text="Quantos Enemies?", bg=style_bg, fg=style_fg, font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=10)
entry_setup_enemies = tk.Entry(janela_setup, width=5)
entry_setup_enemies.grid(row=1, column=1, padx=10)
entry_setup_enemies.insert(0, "2") # Padrão: 2 enemies (ex: Crab e Vulture)

tk.Button(janela_setup, text="Gerar Painel de Controle", command=iniciar_setup, bg="#444444", fg="white").grid(row=2, column=0, columnspan=2, pady=15)

janela_setup.mainloop()