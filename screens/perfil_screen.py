from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.app import App
import database as db
from screens.auth_screens import (make_label, make_input, make_btn, make_link_btn,
                                   msg_label, form_layout, set_bg, spacer,
                                   COR_FUNDO, COR_AZUL, COR_AZUL_ESCURO,
                                   COR_TEXTO, COR_TEXTO2, COR_ERRO, COR_SUCESSO, COR_PERIGO)


def header_bar(titulo, destino):
    bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
    set_bg(bar, (0.07, 0.10, 0.16, 1))
    btn_v = make_link_btn("←")
    btn_v.size_hint_x = None
    btn_v.width = 44
    btn_v.bind(on_press=lambda x: setattr(x.parent.parent, "current", destino))
    bar.add_widget(btn_v)
    bar.add_widget(make_label(titulo, size=17, bold=True, halign="left"))
    return bar


class TelaPerfil(Screen):
    def on_enter(self):
        self.clear_widgets()
        app   = App.get_running_app()
        dados = db.ver_perfil(app.usuario_id)

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)

        # Header
        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "principal"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Meu Perfil", size=17, bold=True, halign="left"))
        root.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        if dados:
            infos = [
                ("Nome",     dados["nome"]    or "—"),
                ("Email",    dados["email"]   or "—"),
                ("Altura",   f'{dados["altura"]} m'   if dados["altura"] else "—"),
                ("Peso",     f'{dados["peso"]} kg'    if dados["peso"]   else "—"),
                ("Idade",    f'{dados["idade"]} anos' if dados["idade"]  else "—"),
                ("Objetivo", dados["objetivo"] or "—"),
                ("Streak",   f'🔥 {dados["streak"]} dia(s)'),
            ]
            for chave, valor in infos:
                row = BoxLayout(size_hint_y=None, height=38, spacing=8)
                row.add_widget(make_label(chave + ":", size=13, color=COR_TEXTO2, halign="left"))
                row.add_widget(make_label(str(valor), size=13, halign="left"))
                layout.add_widget(row)

        layout.add_widget(spacer(12))

        for texto, destino, cor in [
            ("✏️   Editar perfil",   "editar_perfil",   COR_AZUL),
            ("🔑   Trocar senha",    "trocar_senha",    COR_AZUL),
            ("📧   Trocar email",    "trocar_email",    COR_AZUL),
            ("🗑️   Desativar conta", "desativar_conta", COR_PERIGO),
        ]:
            btn = make_btn(texto, color=cor)
            btn.bind(on_press=lambda b, d=destino: setattr(self.manager, "current", d))
            layout.add_widget(btn)

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)


class TelaEditarPerfil(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "perfil"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Editar Perfil", size=17, bold=True, halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Deixe em branco para manter o valor atual.",
                                      size=12, color=COR_TEXTO2))
        layout.add_widget(spacer(8))

        self.altura   = make_input("Altura (ex: 1.75)")
        self.peso     = make_input("Peso (ex: 70.5)")
        self.idade    = make_input("Idade")
        self.objetivo = make_input("Objetivo (ex: Ganhar massa)")
        self.msg      = msg_label()

        btn_salvar = make_btn("SALVAR")
        btn_salvar.bind(on_press=self.salvar)

        for w in [self.altura, self.peso, self.idade, self.objetivo,
                  spacer(4), btn_salvar, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def salvar(self, *args):
        app = App.get_running_app()
        ok, msg = db.editar_perfil(
            app.usuario_id,
            altura   = self.altura.text.strip()   or None,
            peso     = self.peso.text.strip()     or None,
            idade    = self.idade.text.strip()    or None,
            objetivo = self.objetivo.text.strip() or None,
        )
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.altura.text = self.peso.text = self.idade.text = self.objetivo.text = ""

    def on_enter(self):
        self.msg.text = ""


class TelaTrocarSenha(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "perfil"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Trocar Senha", size=17, bold=True, halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        self.senha_atual = make_input("Senha atual", password=True)
        self.nova_senha  = make_input("Nova senha",  password=True)
        self.confirma    = make_input("Confirmar nova senha", password=True)
        self.msg         = msg_label()

        btn_salvar = make_btn("ALTERAR SENHA")
        btn_salvar.bind(on_press=self.salvar)

        for w in [self.senha_atual, self.nova_senha, self.confirma,
                  spacer(4), btn_salvar, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def salvar(self, *args):
        app   = App.get_running_app()
        atual = self.senha_atual.text.strip()
        nova  = self.nova_senha.text.strip()
        conf  = self.confirma.text.strip()
        if not atual or not nova or not conf:
            self.msg.color = COR_ERRO
            self.msg.text  = "Preencha todos os campos."
            return
        if nova != conf:
            self.msg.color = COR_ERRO
            self.msg.text  = "As senhas não coincidem."
            return
        ok, msg = db.trocar_senha(app.usuario_id, atual, nova)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.senha_atual.text = self.nova_senha.text = self.confirma.text = ""

    def on_enter(self):
        self.msg.text = ""


class TelaTrocarEmail(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "perfil"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Trocar Email", size=17, bold=True, halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        self.senha      = make_input("Sua senha atual", password=True)
        self.novo_email = make_input("Novo email")
        self.msg        = msg_label()

        btn_salvar = make_btn("ALTERAR EMAIL")
        btn_salvar.bind(on_press=self.salvar)

        for w in [self.senha, self.novo_email, spacer(4), btn_salvar, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def salvar(self, *args):
        app   = App.get_running_app()
        senha = self.senha.text.strip()
        email = self.novo_email.text.strip()
        if not senha or not email:
            self.msg.color = COR_ERRO
            self.msg.text  = "Preencha todos os campos."
            return
        ok, msg = db.trocar_email(app.usuario_id, senha, email)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.senha.text = self.novo_email.text = ""

    def on_enter(self):
        self.msg.text = ""


class TelaDesativarConta(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "perfil"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Desativar Conta", size=17, bold=True,
                                   color=(0.9, 0.3, 0.3, 1), halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label(
            "Isso irá apagar todos os seus dados.\n"
            "Seu email, senha e nome serão mantidos para reativação futura.",
            size=13, color=COR_TEXTO2))
        layout.add_widget(spacer(8))

        self.senha = make_input("Digite sua senha para confirmar", password=True)
        self.msg   = msg_label()

        btn_desativar = make_btn("DESATIVAR MINHA CONTA", color=COR_PERIGO)
        btn_desativar.bind(on_press=self.desativar)

        for w in [self.senha, spacer(4), btn_desativar, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def desativar(self, *args):
        app   = App.get_running_app()
        senha = self.senha.text.strip()
        if not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "Digite sua senha."
            return
        ok, msg = db.desativar_conta(app.usuario_id, senha)
        if ok:
            app.usuario_id = app.usuario_nome = app.data_cadastro = None
            self.manager.current = "inicio"
        else:
            self.msg.color = COR_ERRO
            self.msg.text  = msg

    def on_enter(self):
        self.msg.text = ""
        self.senha.text = ""