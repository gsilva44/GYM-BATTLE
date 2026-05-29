from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.app import App
from kivy.core.window import Window
import database as db

# ==========================================
#   CORES DO TEMA
# ==========================================
COR_FUNDO        = (0.05, 0.07, 0.12, 1)
COR_FUNDO2       = (0.08, 0.11, 0.18, 1)
COR_AZUL         = (0.10, 0.45, 0.85, 1)
COR_AZUL_ESCURO  = (0.07, 0.30, 0.60, 1)
COR_CINZA        = (0.18, 0.20, 0.26, 1)
COR_CINZA2       = (0.25, 0.27, 0.33, 1)
COR_TEXTO        = (0.90, 0.93, 1.00, 1)
COR_TEXTO2       = (0.55, 0.62, 0.75, 1)
COR_ERRO         = (0.85, 0.25, 0.25, 1)
COR_SUCESSO      = (0.20, 0.75, 0.45, 1)
COR_PERIGO       = (0.55, 0.10, 0.10, 1)

# ==========================================
#   HELPERS DE UI
# ==========================================

def set_bg(widget, color):
    with widget.canvas.before:
        Color(*color)
        rect = Rectangle(pos=widget.pos, size=widget.size)
    widget.bind(pos=lambda w, v: setattr(rect, 'pos', v))
    widget.bind(size=lambda w, v: setattr(rect, 'size', v))


def make_label(text, size=15, bold=False, color=None, halign="center"):
    if color is None:
        color = COR_TEXTO
    lbl = Label(
        text=text,
        font_size=size,
        bold=bold,
        color=color,
        size_hint_y=None,
        halign=halign,
        valign="middle",
    )
    lbl.bind(texture_size=lambda inst, val: setattr(inst, 'height', val[1] + 8))
    lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
    return lbl


def make_input(hint, password=False, on_enter_callback=None):
    inp = TextInput(
        hint_text=hint,
        password=password,
        multiline=False,
        size_hint_y=None,
        height=48,
        font_size=15,
        padding=[14, 13],
        background_color=COR_CINZA,
        foreground_color=COR_TEXTO,
        hint_text_color=COR_TEXTO2,
        cursor_color=COR_AZUL,
    )
    if on_enter_callback:
        inp.bind(on_text_validate=on_enter_callback)
    return inp


def make_btn(text, color=None):
    if color is None:
        color = COR_AZUL
    btn = Button(
        text=text,
        size_hint_y=None,
        height=52,
        font_size=15,
        bold=True,
        background_color=color,
        background_normal="",
        color=COR_TEXTO,
    )
    return btn


def make_link_btn(text):
    return Button(
        text=text,
        size_hint_y=None,
        height=40,
        font_size=13,
        background_color=(0, 0, 0, 0),
        color=COR_AZUL,
    )


def msg_label():
    lbl = Label(
        text="",
        font_size=13,
        size_hint_y=None,
        height=28,
        color=COR_ERRO,
        halign="center",
    )
    lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
    return lbl


def form_layout():
    layout = BoxLayout(
        orientation="vertical",
        padding=[28, 32, 28, 20],
        spacing=12,
        size_hint_y=None,
    )
    layout.bind(minimum_height=layout.setter("height"))
    set_bg(layout, COR_FUNDO)
    return layout


def spacer(h=10):
    return Label(size_hint_y=None, height=h)


def make_header_bar(titulo, tela, destino):
    """Barra de cabeçalho com botão ← Voltar e título."""
    bar = BoxLayout(size_hint_y=None, height=58, padding=[12, 8], spacing=8)
    set_bg(bar, (0.06, 0.09, 0.15, 1))

    btn_v = Button(
        text="← Voltar",
        size_hint_x=None,
        width=100,
        font_size=13,
        bold=True,
        background_color=(0.12, 0.35, 0.65, 1),
        background_normal="",
        color=COR_TEXTO,
    )
    # Usa lambda que lê tela.manager no momento do clique, não na criação
    btn_v.bind(on_press=lambda x: setattr(tela.manager, "current", destino))

    lbl = make_label(titulo, size=17, bold=True, halign="left")

    bar.add_widget(btn_v)
    bar.add_widget(lbl)
    return bar


def make_dica(texto):
    """Caixa de dica de atalhos visível com fundo destacado."""
    from kivy.uix.boxlayout import BoxLayout as BL
    container = BL(
        orientation="horizontal",
        size_hint_y=None,
        height=36,
        padding=[12, 6],
        spacing=6,
    )
    with container.canvas.before:
        Color(0.10, 0.20, 0.35, 1)
        rect = Rectangle(pos=container.pos, size=container.size)
    container.bind(pos=lambda w, v: setattr(rect, 'pos', v))
    container.bind(size=lambda w, v: setattr(rect, 'size', v))

    lbl = Label(
        text=f"⌨  {texto}",
        font_size=11,
        color=(0.55, 0.75, 1.0, 1),
        halign="center",
        valign="middle",
    )
    lbl.bind(size=lambda inst, val: setattr(inst, 'text_size', val))
    container.add_widget(lbl)
    return container


# ==========================================
#   TELA DE INÍCIO
# ==========================================

class TelaInicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=[32, 40, 32, 40], spacing=14)
        set_bg(root, COR_FUNDO)

        logo = Image(
            source="logo.png",
            size_hint=(1, None),
            height=200,
            allow_stretch=True,
            keep_ratio=True,
        )

        sub  = make_label("Sua batalha começa aqui", size=14, color=COR_TEXTO2)
        sep  = spacer(20)
        dica = make_dica("1 = Entrar   2 = Criar Conta   3 = Reativar")

        btn_login    = make_btn("[1]  ENTRAR")
        btn_cadastro = make_btn("[2]  CRIAR CONTA", color=COR_AZUL_ESCURO)
        btn_reativar = make_link_btn("[3]  Reativar conta")

        btn_login.bind(on_press=lambda x: setattr(self.manager, "current", "login"))
        btn_cadastro.bind(on_press=lambda x: setattr(self.manager, "current", "cadastro"))
        btn_reativar.bind(on_press=lambda x: setattr(self.manager, "current", "reativar"))

        self._btn_login    = btn_login
        self._btn_cadastro = btn_cadastro
        self._btn_reativar = btn_reativar

        for w in [logo, sub, sep, dica, spacer(4), btn_login, btn_cadastro, btn_reativar]:
            root.add_widget(w)

        root.add_widget(Label())
        self.add_widget(root)

    def on_enter(self):
        Window.bind(on_key_down=self._on_key)

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if codepoint == '1':
            self.manager.current = "login"
        elif codepoint == '2':
            self.manager.current = "cadastro"
        elif codepoint == '3':
            self.manager.current = "reativar"


# ==========================================
#   TELA DE LOGIN
# ==========================================

class TelaLogin(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        # Header com botão voltar
        outer.add_widget(make_header_bar("Login", self, "inicio"))

        scroll = ScrollView()
        layout = form_layout()

        logo = Image(source="logo.png", size_hint=(1, None), height=110,
                     allow_stretch=True, keep_ratio=True)
        layout.add_widget(logo)
        layout.add_widget(spacer(8))
        layout.add_widget(make_label("Bem-vindo de volta", size=20, bold=True))
        layout.add_widget(spacer(8))

        self.email = make_input("Email")
        self.senha = make_input("Senha", password=True, on_enter_callback=self.fazer_login)
        self.msg   = msg_label()

        btn_entrar = make_btn("ENTRAR  [Enter]")
        btn_entrar.bind(on_press=self.fazer_login)

        dica = make_dica("Tab = próximo campo   Enter = confirmar   Esc = voltar")

        for w in [self.email, self.senha, spacer(4), btn_entrar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.email.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        # Esc = voltar
        if key == 27:
            self.manager.current = "inicio"
            return True
        # Tab = próximo campo
        if key == 9:
            if self.email.focus:
                self.senha.focus = True
            else:
                self.email.focus = True
            return True

    def fazer_login(self, *args):
        email = self.email.text.strip()
        senha = self.senha.text.strip()
        if not email or not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Preencha todos os campos."
            return
        uid, nome, data_cad, erro = db.login(email, senha)
        if erro:
            self.msg.color = COR_ERRO
            self.msg.text  = f"⚠  {erro}"
            return
        app = App.get_running_app()
        app.usuario_id    = uid
        app.usuario_nome  = nome
        app.data_cadastro = data_cad
        self.email.text = self.senha.text = self.msg.text = ""
        self.manager.current = "principal"


# ==========================================
#   TELA DE CADASTRO
# ==========================================

class TelaCadastro(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        outer.add_widget(make_header_bar("Criar Conta", self, "inicio"))

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Criar conta", size=20, bold=True))
        layout.add_widget(spacer(8))

        self.nome  = make_input("Nome")
        self.email = make_input("Email")
        self.senha = make_input("Senha", password=True, on_enter_callback=self.fazer_cadastro)
        self.msg   = msg_label()

        btn_cadastrar = make_btn("CRIAR CONTA  [Enter]")
        btn_cadastrar.bind(on_press=self.fazer_cadastro)

        dica = make_dica("Tab = próximo campo   Enter = confirmar   Esc = voltar")

        for w in [self.nome, self.email, self.senha, spacer(4),
                  btn_cadastrar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.nome.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "inicio"
            return True
        if key == 9:
            if self.nome.focus:
                self.email.focus = True
            elif self.email.focus:
                self.senha.focus = True
            else:
                self.nome.focus = True
            return True

    def fazer_cadastro(self, *args):
        nome  = self.nome.text.strip()
        email = self.email.text.strip()
        senha = self.senha.text.strip()
        if not nome or not email or not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Preencha todos os campos."
            return
        ok, mensagem = db.cadastrar(nome, email, senha)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + mensagem
        if ok:
            self.nome.text = self.email.text = self.senha.text = ""


# ==========================================
#   TELA REATIVAR CONTA
# ==========================================

class TelaReativar(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        outer.add_widget(make_header_bar("Reativar Conta", self, "inicio"))

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Reativar conta", size=20, bold=True))
        layout.add_widget(spacer(8))

        self.email = make_input("Email")
        self.senha = make_input("Senha", password=True, on_enter_callback=self.reativar)
        self.msg   = msg_label()

        btn_reativar = make_btn("REATIVAR  [Enter]")
        btn_reativar.bind(on_press=self.reativar)

        dica = make_dica("Tab = próximo campo   Enter = confirmar   Esc = voltar")

        for w in [self.email, self.senha, spacer(4), btn_reativar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.email.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "inicio"
            return True
        if key == 9:
            if self.email.focus:
                self.senha.focus = True
            else:
                self.email.focus = True
            return True

    def reativar(self, *args):
        email = self.email.text.strip()
        senha = self.senha.text.strip()
        if not email or not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Preencha todos os campos."
            return
        ok, mensagem = db.reativar_conta(email, senha)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + mensagem
        if ok:
            self.email.text = self.senha.text = ""
