import pyautogui
import keyboard
import time
import random
import threading
import tkinter as tk

# --- CONFIGURAÇÕES FIXAS ---
BOTAO_1 = (1050, 580)
BOTAO_2 = (400, 575)
BOTAO_3 = (850, 575)
X_BOTAO_ACEITAR = 1050
IMAGEM_ALVO = 'alvo_gem2.png' 
# ---------------------------------

bot_ativo = False
AREA_BUSCA_GEM = None

def atualizar_preview():
    """Lê os campos de texto, calcula a área e desenha o retângulo"""
    global AREA_BUSCA_GEM
    try:
        # Pega os valores digitados e converte para número inteiro
        x1 = int(entry_x1.get())
        y1 = int(entry_y1.get())
        x2 = int(entry_x2.get())
        y2 = int(entry_y2.get())
        
        # Calcula X e Y iniciais (sempre o menor valor) e a Largura/Altura
        x = min(x1, x2)
        y = min(y1, y2)
        w = abs(x1 - x2)
        h = abs(y1 - y2)
        
        if w == 0 or h == 0:
            print("[-] AVISO: A área não pode ter largura ou altura igual a zero.")
            return

        AREA_BUSCA_GEM = (x, y, w, h)
        
        # Atualiza a posição e tamanho da janela transparente (retângulo vermelho)
        janela_area.geometry(f"{w}x{h}+{x}+{y}")
        print(f"[ÁREA] Retângulo atualizado: {AREA_BUSCA_GEM}")
        
    except ValueError:
        print("[-] ERRO: Por favor, digite apenas números válidos nas coordenadas.")

def toggle_bot():
    """Liga e desliga a rotina de cliques usando F9"""
    global bot_ativo
    
    if AREA_BUSCA_GEM is None:
        print("[-] AVISO: Defina as coordenadas e clique em 'Preview' antes de iniciar!")
        return

    bot_ativo = not bot_ativo
    if bot_ativo:
        lbl_status.config(text="STATUS: ATIVADO", fg="#00FF00")
        print("[+] Bot Iniciado!")
    else:
        lbl_status.config(text="STATUS: PAUSADO", fg="#FF0000")
        print("[-] Bot Pausado!")

def delay_aleatorio():
    time.sleep(random.uniform(0.05, 0.1))

def clique_firme(x, y=None):
    if y is not None:
        pyautogui.moveTo(x, y) 
    pyautogui.mouseDown()      
    time.sleep(0.1)            
    pyautogui.mouseUp()        

def rotina_do_bot():
    """A rotina principal que roda em loop numa thread separada"""
    while True:
        if bot_ativo:
            try:
                # PASSO 1
                clique_firme(BOTAO_1[0], BOTAO_1[1])
                delay_aleatorio()

                # PASSO 2
                clique_firme(BOTAO_2[0], BOTAO_2[1])
                time.sleep(0.5)

                # PASSO 3: Busca Dinâmica
                ocorrencias = pyautogui.locateAllOnScreen(
                    IMAGEM_ALVO, 
                    region=AREA_BUSCA_GEM, 
                    confidence=0.61
                )

                trades_encontrados = list(ocorrencias)

                if trades_encontrados:
                    y_ja_clicados = []

                    for gema in trades_encontrados:
                        y_dinamico = int(gema.top + (gema.height / 2))
                        ja_clicado = any(abs(y_dinamico - y_anterior) < 20 for y_anterior in y_ja_clicados)
                        
                        if not ja_clicado:
                            print(f"Gema encontrada no Y={y_dinamico}! Aceitando...")
                            clique_firme(X_BOTAO_ACEITAR, y_dinamico)
                            y_ja_clicados.append(y_dinamico)
                            time.sleep(0.1)
                else:
                    pass

                # PASSO 4
                clique_firme(BOTAO_3[0], BOTAO_3[1])
                delay_aleatorio()

            except Exception as e:
                print(f"Aviso na rotina: {e}")
                time.sleep(1)
        else:
            time.sleep(0.1)

# ==========================================
# --- INTERFACE GRÁFICA (Painel de Controle)
# ==========================================
root = tk.Tk()
root.title("Bot Leaf Blower")
root.attributes('-topmost', True) # Mantém a janela sempre por cima
root.geometry("280x180+10+10")
root.configure(bg="#222222")

# Estilo padrão para os textos
style_bg = "#222222"
style_fg = "white"

lbl_status = tk.Label(root, text="STATUS: PAUSADO", fg="#FF0000", bg=style_bg, font=("Consolas", 12, "bold"))
lbl_status.grid(row=0, column=0, columnspan=4, pady=10)

# Linha do Ponto Inicial (X1, Y1)
tk.Label(root, text="Início (X,Y):", bg=style_bg, fg=style_fg).grid(row=1, column=0, padx=5, sticky="e")
entry_x1 = tk.Entry(root, width=6)
entry_x1.grid(row=1, column=1, padx=2)
entry_x1.insert(0, "290") # Valor padrão inicial para facilitar

entry_y1 = tk.Entry(root, width=6)
entry_y1.grid(row=1, column=2, padx=2)
entry_y1.insert(0, "165") # Valor padrão inicial

# Linha do Ponto Final (X2, Y2)
tk.Label(root, text="Fim (X,Y):", bg=style_bg, fg=style_fg).grid(row=2, column=0, padx=5, pady=5, sticky="e")
entry_x2 = tk.Entry(root, width=6)
entry_x2.grid(row=2, column=1, padx=2)
entry_x2.insert(0, "345") # 290 + 55 (largura antiga)

entry_y2 = tk.Entry(root, width=6)
entry_y2.grid(row=2, column=2, padx=2)
entry_y2.insert(0, "525") # 165 + 360 (altura antiga)

# Botão Preview
btn_preview = tk.Button(root, text="Preview Retângulo", command=atualizar_preview, bg="#444444", fg="white", cursor="hand2")
btn_preview.grid(row=3, column=0, columnspan=4, pady=10, ipadx=10)

# Instruções de atalho
tk.Label(root, text="[F9] Iniciar/Pausar | [F10] Fechar", bg=style_bg, fg="#AAAAAA", font=("Arial", 8)).grid(row=4, column=0, columnspan=4)

# --- JANELA DO RETÂNGULO DE BUSCA (A linha vermelha) ---
janela_area = tk.Toplevel(root)
janela_area.overrideredirect(True)
janela_area.attributes('-topmost', True)
janela_area.attributes('-transparentcolor', 'black')
janela_area.geometry("0x0+0+0") # Começa escondido

canvas = tk.Canvas(janela_area, bg='black', highlightthickness=3, highlightbackground='red')
canvas.pack(fill=tk.BOTH, expand=True)

# --- ATALHOS GLOBAIS DE TECLADO ---
keyboard.add_hotkey('f9', toggle_bot)
keyboard.add_hotkey('f10', lambda: root.destroy())

# Inicia a thread do Bot
thread_bot = threading.Thread(target=rotina_do_bot, daemon=True)
thread_bot.start()

print("="*40)
print("PAINEL DE CONTROLE PRONTO!")
print("1. Digite as coordenadas X e Y iniciais e finais.")
print("2. Clique em 'Preview Retângulo' para visualizar a área.")
print("3. Pressione F9 para Iniciar/Pausar a automação.")
print("="*40)

# Roda a interface
root.mainloop()