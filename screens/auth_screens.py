from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.app import App
import database as db

# ==========================================
#   CORES DO TEMA
# ==========================================
COR_FUNDO        = (0.05, 0.07, 0.12, 1)      # azul bem escuro
COR_FUNDO2       = (0.08, 0.11, 0.18, 1)      # azul escuro cards
COR_AZUL         = (0.10, 0.45, 0.85, 1)      # azul principal
COR_AZUL_ESCURO  = (0.07, 0.30, 0.60, 1)      # azul botão hover
COR_CINZA        = (0.18, 0.20, 0.26, 1)      # cinza escuro input
COR_CINZA2       = (0.25, 0.27, 0.33, 1)      # cinza borda
COR_TEXTO        = (0.90, 0.93, 1.00, 1)      # branco azulado
COR_TEXTO2       = (0.55, 0.62, 0.75, 1)      # cinza azulado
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


def make_input(hint, password=False):
    return TextInput(
        hint_text=hint,
        password=password,
        multiline=False,
        size_hint_y=None,
        height=46,
        font_size=15,
        padding=[14, 12],
        background_color=COR_CINZA,
        foreground_color=COR_TEXTO,
        hint_text_color=COR_TEXTO2,
        cursor_color=COR_AZUL,
    )


def make_btn(text, color=None):
    if color is None:
        color = COR_AZUL
    btn = Button(
        text=text,
        size_hint_y=None,
        height=50,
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
        height=38,
        font_size=13,
        background_color=(0, 0, 0, 0),
        color=COR_AZUL,
    )


def msg_label():
    lbl = Label(
        text="",
        font_size=13,
        size_hint_y=None,
        height=26,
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
    s = Label(size_hint_y=None, height=h)
    return s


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

        sub = make_label("Sua batalha começa aqui", size=14, color=COR_TEXTO2)
        sep = Label(size_hint_y=None, height=20)

        btn_login    = make_btn("ENTRAR")
        btn_cadastro = make_btn("CRIAR CONTA", color=COR_AZUL_ESCURO)
        btn_reativar = make_link_btn("Reativar conta")

        btn_login.bind(on_press=lambda x: setattr(self.manager, "current", "login"))
        btn_cadastro.bind(on_press=lambda x: setattr(self.manager, "current", "cadastro"))
        btn_reativar.bind(on_press=lambda x: setattr(self.manager, "current", "reativar"))

        for w in [logo, sub, sep, btn_login, btn_cadastro, btn_reativar]:
            root.add_widget(w)

        root.add_widget(Label())
        self.add_widget(root)


# ==========================================
#   TELA DE LOGIN
# ==========================================

class TelaLogin(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        scroll = ScrollView()
        layout = form_layout()

        logo = Image(source="logo.png", size_hint=(1, None), height=130,
                     allow_stretch=True, keep_ratio=True)
        layout.add_widget(logo)
        layout.add_widget(spacer(8))
        layout.add_widget(make_label("Bem-vindo de volta", size=20, bold=True))
        layout.add_widget(spacer(8))

        self.email = make_input("Email")
        self.senha = make_input("Senha", password=True)
        self.msg   = msg_label()

        btn_entrar = make_btn("ENTRAR")
        btn_voltar = make_link_btn("← Voltar")

        btn_entrar.bind(on_press=self.fazer_login)
        btn_voltar.bind(on_press=lambda x: setattr(self.manager, "current", "inicio"))

        for w in [self.email, self.senha, spacer(4),
                  btn_entrar, self.msg, btn_voltar]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def fazer_login(self, *args):
        email = self.email.text.strip()
        senha = self.senha.text.strip()
        if not email or not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "Preencha todos os campos."
            return
        uid, nome, data_cad, erro = db.login(email, senha)
        if erro:
            self.msg.color = COR_ERRO
            self.msg.text  = erro
            return
        app = App.get_running_app()
        app.usuario_id    = uid
        app.usuario_nome  = nome
        app.data_cadastro = data_cad
        self.email.text = self.senha.text = self.msg.text = ""
        self.manager.current = "principal"

    def on_enter(self):
        self.msg.text = ""


# ==========================================
#   TELA DE CADASTRO
# ==========================================

class TelaCadastro(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Criar conta", size=20, bold=True))
        layout.add_widget(spacer(8))

        self.nome  = make_input("Nome")
        self.email = make_input("Email")
        self.senha = make_input("Senha", password=True)
        self.msg   = msg_label()

        btn_cadastrar = make_btn("CRIAR CONTA")
        btn_voltar    = make_link_btn("← Voltar")

        btn_cadastrar.bind(on_press=self.fazer_cadastro)
        btn_voltar.bind(on_press=lambda x: setattr(self.manager, "current", "inicio"))

        for w in [self.nome, self.email, self.senha, spacer(4),
                  btn_cadastrar, self.msg, btn_voltar]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def fazer_cadastro(self, *args):
        nome  = self.nome.text.strip()
        email = self.email.text.strip()
        senha = self.senha.text.strip()
        if not nome or not email or not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "Preencha todos os campos."
            return
        ok, mensagem = db.cadastrar(nome, email, senha)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = mensagem
        if ok:
            self.nome.text = self.email.text = self.senha.text = ""

    def on_enter(self):
        self.msg.text = ""


# ==========================================
#   TELA REATIVAR CONTA
# ==========================================

class TelaReativar(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Reativar conta", size=20, bold=True))
        layout.add_widget(spacer(8))

        self.email = make_input("Email")
        self.senha = make_input("Senha", password=True)
        self.msg   = msg_label()

        btn_reativar = make_btn("REATIVAR")
        btn_voltar   = make_link_btn("← Voltar")

        btn_reativar.bind(on_press=self.reativar)
        btn_voltar.bind(on_press=lambda x: setattr(self.manager, "current", "inicio"))

        for w in [self.email, self.senha, spacer(4),
                  btn_reativar, self.msg, btn_voltar]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def reativar(self, *args):
        email = self.email.text.strip()
        senha = self.senha.text.strip()
        if not email or not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "Preencha todos os campos."
            return
        ok, mensagem = db.reativar_conta(email, senha)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = mensagem
        if ok:
            self.email.text = self.senha.text = ""

    def on_enter(self):
        self.msg.text = ""