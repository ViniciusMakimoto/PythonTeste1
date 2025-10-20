import tkinter as tk
from tkinter import ttk, font
import random # TODO: REMOVER DEPOIS

# --- Configurações de Estilo ---
# Paleta de cores e fontes para manter a consistência visual.
# Usar um tema escuro pode ser menos cansativo para os olhos em ambientes de controle.
COLOR_BACKGROUND = "#2d2d2d"
COLOR_FRAME = "#3c3c3c"
COLOR_TEXT = "#f0f0f0"
COLOR_PRIMARY = "#007acc"
COLOR_SUCCESS = "#28a745"
COLOR_DANGER = "#dc3545"
COLOR_WARNING = "#ffc107"
FONT_BOLD = ("Segoe UI", 12, "bold")
FONT_NORMAL = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 18, "bold")

class AutomationApp(tk.Tk):
    """
    Classe principal da aplicação. Gerencia a janela principal e a troca de telas (frames).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Configuração da Janela Principal ---
        self.title("Sistema de Controle e Automação de Testes")
        self.geometry("1000x650")
        self.configure(bg=COLOR_BACKGROUND)

        # --- Estilo dos Widgets ---
        # Centraliza a configuração de estilo para Ttk widgets.
        style = ttk.Style(self)
        style.theme_use("clam") # 'clam' é um tema moderno e customizável
        
        # Estilo para os Frames
        style.configure("TFrame", background=COLOR_FRAME)
        
        # Estilo para os Botões
        style.configure("TButton", 
                        background=COLOR_PRIMARY, 
                        foreground="white", 
                        font=FONT_NORMAL,
                        padding=(10, 5),
                        borderwidth=0)
        style.map("TButton", background=[("active", "#005f9e")])
        
        # Estilo para os Labels
        style.configure("TLabel", background=COLOR_FRAME, foreground=COLOR_TEXT, font=FONT_NORMAL)
        style.configure("Title.TLabel", font=FONT_TITLE, foreground=COLOR_PRIMARY)
        style.configure("Header.TLabel", font=FONT_BOLD)
        
        # Estilo para os Checkbuttons (usados como switch)
        style.configure("Switch.TCheckbutton", font=FONT_NORMAL)
        
        # --- Estrutura Principal (Grid) ---
        # Divide a janela em duas colunas: Navegação (esquerda) e Conteúdo (direita)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Container dos Frames ---
        # Um container que ocupará a área de conteúdo e onde as telas serão empilhadas.
        container = ttk.Frame(self)
        container.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        
        # --- Frame de Navegação ---
        self.create_navigation_frame()
        
        # --- Dicionário de Telas ---
        # Armazena as diferentes telas da aplicação.
        self.frames = {}
        for F in (DashboardScreen, ManualControlScreen, AutomatedTestsScreen, SensorsScreen, LogsScreen):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # Inicia mostrando a tela do Dashboard
        self.show_frame("DashboardScreen")

    def create_navigation_frame(self):
        """Cria o menu lateral de navegação."""
        nav_frame = ttk.Frame(self, width=200)
        nav_frame.grid(row=0, column=0, sticky="nsw", padx=(10, 0), pady=10)
        nav_frame.grid_rowconfigure(5, weight=1) # Espaçador

        # Título da Navegação
        app_title = ttk.Label(nav_frame, text="AUTOMAÇÃO HVAC", font=FONT_BOLD, 
                              foreground=COLOR_PRIMARY, background=COLOR_FRAME)
        app_title.grid(row=0, column=0, pady=(10, 30), padx=10)
        
        # Botões de Navegação
        nav_buttons = {
            "Painel Principal": "DashboardScreen",
            "Controle Manual": "ManualControlScreen",
            "Testes Automatizados": "AutomatedTestsScreen",
            "Monitor de Sensores": "SensorsScreen",
            "Logs e Relatórios": "LogsScreen"
        }
        
        for i, (text, name) in enumerate(nav_buttons.items(), 1):
            button = ttk.Button(nav_frame, text=text,
                                command=lambda name=name: self.show_frame(name))
            button.grid(row=i, column=0, sticky="ew", padx=10, pady=5)

    def show_frame(self, page_name):
        """Eleva o frame solicitado para o topo, tornando-o visível."""
        frame = self.frames[page_name]
        frame.tkraise()


class BaseScreen(ttk.Frame):
    """Classe base para todas as telas, para evitar repetição de código."""
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
    
    def create_header(self, title):
        """Cria um cabeçalho padrão para cada tela."""
        header = ttk.Label(self, text=title, style="Title.TLabel")
        header.pack(pady=20, padx=20, anchor="w")

# --- Telas da Aplicação ---

class DashboardScreen(BaseScreen):
    """Tela principal com um resumo do status dos equipamentos."""
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.create_header("Painel Principal - Status do Sistema")
        
        self.equipment_widgets = {} # Dicionário para guardar os widgets de cada equipamento

        content_frame = ttk.Frame(self)
        content_frame.pack(expand=True, fill="both", padx=20, pady=10)

        # Layout em grid para os cards de status
        content_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="group1")
        content_frame.grid_rowconfigure((0, 1), weight=1, uniform="group2")
        
        equipments = {
            "Ventilador Insuflamento": (0, COLOR_PRIMARY), #COLOR_WARNING
            "Ventilador Exaustão": (0, COLOR_PRIMARY),
            "Aquecedor": (0, COLOR_PRIMARY),
            "Umidificador": (0, COLOR_PRIMARY),
            "Válvula Água Gelada": (0, COLOR_PRIMARY)
        }
        
        # Cria um card de status para cada equipamento
        row, col = 0, 0
        for name, (status, color) in equipments.items():
            widgets = self.create_status_card(content_frame, name, status, color)
            widgets['card'].grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            self.equipment_widgets[name] = widgets # Armazena os widgets
            col += 1
            if col > 2:
                col = 0
                row += 1
        
        # Inicia o loop de atualização
        self.update_status()

    def create_status_card(self, parent, name, status, color):
        card = tk.Frame(parent, bg=COLOR_FRAME, relief="solid", bd=1, highlightbackground=color, highlightthickness=2)
        
        label_name = ttk.Label(card, text=name, style="Header.TLabel")
        label_name.pack(pady=(20, 10))
        
        status_frame = ttk.Frame(card)
        status_frame.pack(pady=(10, 20), expand=True)
        
        status_indicator = tk.Label(status_frame, text="●", font=("Segoe UI", 20), fg=color, bg=COLOR_FRAME)
        status_indicator.pack(side="left", padx=(0, 10))
        
        label_status = ttk.Label(status_frame, text=status, font=FONT_NORMAL)
        label_status.pack(side="left")
        
        # Retorna um dicionário com os widgets que precisam ser atualizados
        return {'card': card, 'status_label': label_status, 'indicator': status_indicator}

    def update_status(self):
        """
        Simula a obtenção de novos dados e atualiza os widgets de status.
        Esta função será onde você colocará sua lógica para obter dados reais.
        """
        # --- INÍCIO DA LÓGICA DE SIMULAÇÃO (Substitua por seus dados) ---
        for name, widgets in self.equipment_widgets.items(): # TODO: USAR O NAME E PADRONIZAR NO OUTRO MODULO OS NAMES.
            value = random.choice([0, 1, 2, 3, 4, 5, 6])

            new_status = value

            #if "Válvula" in name:
            #    new_status = value
                #new_color = COLOR_SUCCESS if is_on else COLOR_PRIMARY
            #else:
            #    new_status = "Ligado" if value else "Desligado"
                #new_color = COLOR_SUCCESS if is_on else COLOR_WARNING
        # --- FIM DA LÓGICA DE SIMULAÇÃO ---
        
            # Atualiza a interface gráfica com os novos dados
            widgets['status_label'].config(text=new_status)
            #widgets['indicator'].config(fg=new_color)
            #widgets['card'].config(highlightbackground=new_color)

        # Agenda a próxima atualização para daqui a 2 segundos (2000 ms)
        self.after(2000, self.update_status)

class ManualControlScreen(BaseScreen):
    """Tela para controle manual de cada equipamento."""
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.create_header("Controle Manual dos Equipamentos")

        main_frame = ttk.Frame(self)
        main_frame.pack(expand=True, fill="both", padx=20, pady=10)
        main_frame.grid_columnconfigure(0, weight=2)
        main_frame.grid_columnconfigure((1, 2), weight=1)

        # --- Cria os frames de controle ---
        self.create_system_group(main_frame, "Sistema").grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.create_control_group(main_frame, "Equipamentos").grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
    def create_control_group(self, parent, title):
        group_frame = ttk.LabelFrame(parent, text=title, style="TFrame")

        self.create_control(group_frame, "Ventilador de Insuflamento").pack(fill="x", padx=15, pady=10)
        self.create_control(group_frame, "Ventilador de Exaustão     ").pack(fill="x", padx=15, pady=10)
        self.create_control(group_frame, "Umidificador                    ").pack(fill="x", padx=15, pady=10)
        self.create_control(group_frame, "Aquecedor                       ").pack(fill="x", padx=15, pady=10)
        self.create_control(group_frame, "Válvula de Água Gelada    ").pack(fill="x", padx=15, pady=10)
            
        return group_frame

    def create_control(self, parent, name):

        frame = ttk.Frame(parent)
        
        # Switch On/Off
        ttk.Checkbutton(frame, text=f"Ligar {name}", style="Switch.TCheckbutton").pack(side="left")
        
        #check, var = self.create_check_button(frame, "Forçamento", )
        # Slider de velocidade
        ttk.Label(frame, text="Velocidade:").pack(side="left", padx=(20, 5))
        scale = ttk.Scale(frame, from_=0, to=100, orient="horizontal")
        scale.pack(side="left", fill="x", expand=True)
        
        return frame
    
    def create_system_group(self, parent, title):
        group_frame = ttk.LabelFrame(parent, text=title, style="TFrame")

        ttk.Label(group_frame).pack()
        
        self.BotZerarEXP = ttk.Button(group_frame, text="Zerar EXP", command=self.onZerarEXP).pack(side="left", padx=10)
        self.BotHoraria, self.varHoraria = self.create_check_button(group_frame, "Habilita Prog. Horária", self.onHoraria, 1)
        self.BotNoturna, self.varNoturna = self.create_check_button(group_frame, "Habilita Prog. Horária Noturna", self.onNoturna, 0)
        self.BotForcamento, self.varForcamento = self.create_check_button(group_frame, "Forçar todos", self.forcarTodos, 0)

        return group_frame
    
    def create_check_button(self, parent, name, command, initialstate= 0):

        variable = tk.IntVar()
        variable.set(initialstate)

        checkButton = ttk.Checkbutton(parent, text=name, style="Switch.TCheckbutton", command= command, variable=variable)
        checkButton.pack(side="left", padx=10)

        return checkButton, variable
    
    def onZerarEXP(self):
        print("aaaa")

    def onHoraria(self):
        state = self.varHoraria.get()
        print(state)

    def onNoturna(self):
        state = self.varNoturna.get()
        print(state)

    def forcarTodos(self):
        state = self.varForcamento.get()
        print(state)



class AutomatedTestsScreen(BaseScreen):
    """Tela para carregar e executar sequências de testes automatizados."""
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.create_header("Execução de Testes Automatizados")
        
        # --- Layout Principal ---
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)
        
        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(expand=True, fill="both", padx=20, pady=10)
        
        # --- Controles Superiores ---
        ttk.Label(top_frame, text="Selecionar Sequência de Teste:").pack(side="left", padx=(0, 10))
        
        test_options = ["Teste Completo do Sistema", "Teste de Aquecimento", "Teste de Resfriamento", "Teste de Segurança"]
        self.test_combo = ttk.Combobox(top_frame, values=test_options, state="readonly")
        self.test_combo.pack(side="left", fill="x", expand=True, padx=5)
        self.test_combo.set(test_options[0])

        ttk.Button(top_frame, text="Importar Parâmetros").pack(side="left", padx=5)
        ttk.Button(top_frame, text="Iniciar Teste").pack(side="left", padx=5)
        ttk.Button(top_frame, text="Parar Teste").pack(side="left", padx=5)
        
        # --- Visualização dos Passos do Teste ---
        cols = ("#", "Passo", "Status", "Detalhes")
        self.tree = ttk.Treeview(bottom_frame, columns=cols, show="headings")
        
        for col in cols:
            self.tree.heading(col, text=col)
        self.tree.column("#", width=50, anchor="center")
        self.tree.column("Status", width=100, anchor="center")
        
        self.tree.pack(expand=True, fill="both")
        
        # Dados de exemplo
        steps = [
            (1, "Ligar Ventilador Insuflamento a 50%", "Aguardando", ""),
            (2, "Verificar sensor de fluxo de ar", "Aguardando", ""),
            (3, "Ligar Aquecedor", "Aguardando", ""),
            (4, "Aguardar temperatura atingir 30°C", "Aguardando", ""),
            (5, "Desligar Aquecedor", "Aguardando", ""),
            (6, "Desligar Ventilador", "Aguardando", "")
        ]
        for step in steps:
            self.tree.insert("", "end", values=step)


class SensorsScreen(BaseScreen):
    """Tela para visualizar os dados dos sensores em tempo real."""
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.create_header("Monitoramento de Sensores")

        main_frame = ttk.Frame(self)
        main_frame.pack(expand=True, fill="both", padx=20, pady=10)
        main_frame.grid_columnconfigure((0, 1), weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        
        self.create_analog_sensors_view(main_frame).grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.create_digital_sensors_view(main_frame).grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

    def create_analog_sensors_view(self, parent):
        frame = ttk.LabelFrame(parent, text="Sensores Analógicos")
        
        sensors = {
            "Temperatura Ambiente": "22.5 °C",
            "Umidade Relativa": "58 %",
            "Pressão do Duto": "150 Pa",
            "Temperatura da Água": "7.2 °C",
            "Nível de CO2": "450 ppm"
        }
        
        for i, (name, value) in enumerate(sensors.items()):
            ttk.Label(frame, text=name + ":", font=FONT_BOLD).grid(row=i, column=0, sticky="w", padx=15, pady=8)
            ttk.Label(frame, text=value, font=FONT_NORMAL).grid(row=i, column=1, sticky="e", padx=15, pady=8)
            
        return frame

    def create_digital_sensors_view(self, parent):
        frame = ttk.LabelFrame(parent, text="Sensores Digitais")

        sensors = {
            "Status Pressostato": ("OK", COLOR_SUCCESS),
            "Alarme de Incêndio": ("Normal", COLOR_SUCCESS),
            "Status do Filtro": ("Limpo", COLOR_SUCCESS),
            "Falha no Ventilador": ("Não", COLOR_SUCCESS),
            "Porta de Acesso": ("Fechada", COLOR_PRIMARY)
        }
        
        for i, (name, (status, color)) in enumerate(sensors.items()):
            ttk.Label(frame, text=name + ":", font=FONT_BOLD).grid(row=i, column=0, sticky="w", padx=15, pady=8)
            ttk.Label(frame, text=status, foreground=color, font=FONT_BOLD).grid(row=i, column=1, sticky="e", padx=15, pady=8)

        return frame


class LogsScreen(BaseScreen):
    """Tela para exibir logs e permitir a exportação."""
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.create_header("Logs e Relatórios")
        
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Button(top_frame, text="Exportar Relatório (.txt)").pack(side="right")
        ttk.Button(top_frame, text="Limpar Logs").pack(side="right", padx=10)
        
        log_text = tk.Text(self, height=10, width=50, bg=COLOR_BACKGROUND, fg=COLOR_TEXT, 
                           font=("Consolas", 10), relief="solid", bd=1)
        log_text.pack(expand=True, fill="both", padx=20, pady=10)
        
        # --- Adiciona logs de exemplo ---
        log_messages = [
            "[INFO] - 2025-10-18 10:30:00 - Sistema iniciado.",
            "[INFO] - 2025-10-18 10:31:15 - Teste 'Teste de Aquecimento' iniciado pelo usuário.",
            "[CMD] - 2025-10-18 10:31:16 - Ligando Ventilador de Insuflamento em 50%.",
            "[CMD] - 2025-10-18 10:31:20 - Ligando Aquecedor.",
            "[STATUS] - 2025-10-18 10:32:05 - Temperatura atingiu 30.1°C.",
            "[SUCCESS] - 2025-10-18 10:32:05 - Passo 4 do teste concluído com sucesso.",
            "[WARN] - 2025-10-18 10:33:00 - Nível de CO2 acima do ideal (800 ppm).",
            "[INFO] - 2025-10-18 10:34:00 - Teste 'Teste de Aquecimento' finalizado."
        ]
        
        for msg in log_messages:
            log_text.insert("end", msg + "\n")
        
        log_text.config(state="disabled")


if __name__ == "__main__":
    app = AutomationApp()
    app.mainloop()
