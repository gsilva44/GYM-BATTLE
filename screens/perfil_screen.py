from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.app import App
from kivy.core.window import Window
import database as db
from screens.auth_screens import (make_label, make_input, make_btn, make_link_btn,
                                   msg_label, form_layout, set_bg, spacer,
                                   make_header_bar, make_dica,
                                   COR_FUNDO, COR_AZUL, COR_AZUL_ESCURO,
                                   COR_TEXTO, COR_TEXTO2, COR_ERRO, COR_SUCESSO, COR_PERIGO)


class TelaPerfil(Screen):
    def on_enter(self):
        self.clear_widgets()
        Window.bind(on_key_down=self._on_key)
        app   = App.get_running_app()
        dados = db.ver_perfil(app.usuario_id)

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)
        root.add_widget(make_header_bar("Meu Perfil", self, "principal"))

        scroll = ScrollView()
        layout = form_layout()

        if dados:
            infos = [
                ("👤 Nome",     dados["nome"]    or "—"),
                ("📧 Email",    dados["email"]   or "—"),
                ("📏 Altura",   f'{dados["altura"]} m'   if dados["altura"] else "—"),
                ("⚖️ Peso",     f'{dados["peso"]} kg'    if dados["peso"]   else "—"),
                ("🎂 Idade",    f'{dados["idade"]} anos' if dados["idade"]  else "—"),
                ("🎯 Objetivo", dados["objetivo"] or "—"),
                ("🔥 Streak",   f'{dados["streak"]} dia(s)'),
            ]
            for chave, valor in infos:
                row = BoxLayout(size_hint_y=None, height=40, spacing=8)
                row.add_widget(make_label(chave + ":", size=13, color=COR_TEXTO2, halign="left"))
                row.add_widget(make_label(str(valor), size=13, halign="left"))
                layout.add_widget(row)

        layout.add_widget(spacer(12))

        opcoes = [
            ("1", "✏️   Editar perfil",   "editar_perfil",   COR_AZUL),
            ("2", "🔑   Trocar senha",    "trocar_senha",    COR_AZUL),
            ("3", "📧   Trocar email",    "trocar_email",    COR_AZUL),
            ("4", "🗑️   Desativar conta", "desativar_conta", COR_PERIGO),
        ]
        for num, texto, destino, cor in opcoes:
            btn = make_btn(f"[{num}]  {texto}", color=cor)
            btn.bind(on_press=lambda b, d=destino: setattr(self.manager, "current", d))
            layout.add_widget(btn)

        layout.add_widget(spacer(8))
        layout.add_widget(make_dica("1-4 = atalhos   Esc = voltar"))

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "principal"
            return True
        mapa = {'1': "editar_perfil", '2': "trocar_senha",
                '3': "trocar_email",  '4': "desativar_conta"}
        if codepoint in mapa:
            self.manager.current = mapa[codepoint]
            return True


class TelaEditarPerfil(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Editar Perfil", self, "perfil"))

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Deixe em branco para manter o valor atual.",
                                      size=12, color=COR_TEXTO2))
        layout.add_widget(spacer(8))

        self.altura   = make_input("Altura (ex: 1.75)")
        self.peso     = make_input("Peso (ex: 70.5)")
        self.idade    = make_input("Idade")
        self.objetivo = make_input("Objetivo (ex: Ganhar massa)",
                                   on_enter_callback=self.salvar)
        self.msg      = msg_label()

        btn_salvar = make_btn("SALVAR  [Enter]")
        btn_salvar.bind(on_press=self.salvar)

        dica = make_dica("Tab = próximo campo   Enter = salvar   Esc = voltar")

        for w in [self.altura, self.peso, self.idade, self.objetivo,
                  spacer(4), btn_salvar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.altura.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "perfil"
            return True
        campos = [self.altura, self.peso, self.idade, self.objetivo]
        if key == 9:
            for i, c in enumerate(campos):
                if c.focus:
                    campos[(i + 1) % len(campos)].focus = True
                    return True
            campos[0].focus = True
            return True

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
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.altura.text = self.peso.text = self.idade.text = self.objetivo.text = ""


class TelaTrocarSenha(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Trocar Senha", self, "perfil"))

        scroll = ScrollView()
        layout = form_layout()

        self.senha_atual = make_input("Senha atual", password=True)
        self.nova_senha  = make_input("Nova senha",  password=True)
        self.confirma    = make_input("Confirmar nova senha", password=True,
                                      on_enter_callback=self.salvar)
        self.msg         = msg_label()

        btn_salvar = make_btn("ALTERAR SENHA  [Enter]")
        btn_salvar.bind(on_press=self.salvar)

        dica = make_dica("Tab = próximo campo   Enter = salvar   Esc = voltar")

        for w in [self.senha_atual, self.nova_senha, self.confirma,
                  spacer(4), btn_salvar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.senha_atual.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "perfil"
            return True
        campos = [self.senha_atual, self.nova_senha, self.confirma]
        if key == 9:
            for i, c in enumerate(campos):
                if c.focus:
                    campos[(i + 1) % len(campos)].focus = True
                    return True
            campos[0].focus = True
            return True

    def salvar(self, *args):
        app   = App.get_running_app()
        atual = self.senha_atual.text.strip()
        nova  = self.nova_senha.text.strip()
        conf  = self.confirma.text.strip()
        if not atual or not nova or not conf:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Preencha todos os campos."
            return
        if nova != conf:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  As senhas não coincidem."
            return
        ok, msg = db.trocar_senha(app.usuario_id, atual, nova)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.senha_atual.text = self.nova_senha.text = self.confirma.text = ""


class TelaTrocarEmail(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Trocar Email", self, "perfil"))

        scroll = ScrollView()
        layout = form_layout()

        self.senha      = make_input("Sua senha atual", password=True)
        self.novo_email = make_input("Novo email", on_enter_callback=self.salvar)
        self.msg        = msg_label()

        btn_salvar = make_btn("ALTERAR EMAIL  [Enter]")
        btn_salvar.bind(on_press=self.salvar)

        dica = make_dica("Tab = próximo campo   Enter = salvar   Esc = voltar")

        for w in [self.senha, self.novo_email, spacer(4), btn_salvar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.senha.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "perfil"
            return True
        if key == 9:
            if self.senha.focus:
                self.novo_email.focus = True
            else:
                self.senha.focus = True
            return True

    def salvar(self, *args):
        app   = App.get_running_app()
        senha = self.senha.text.strip()
        email = self.novo_email.text.strip()
        if not senha or not email:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Preencha todos os campos."
            return
        ok, msg = db.trocar_email(app.usuario_id, senha, email)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.senha.text = self.novo_email.text = ""


class TelaDesativarConta(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Desativar Conta", self, "perfil"))

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("⚠  ATENÇÃO", size=16, bold=True,
                                      color=(0.9, 0.3, 0.3, 1)))
        layout.add_widget(spacer(4))
        layout.add_widget(make_label(
            "Isso irá apagar todos os seus dados.\n"
            "Seu email e senha serão mantidos para reativação futura.",
            size=13, color=COR_TEXTO2))
        layout.add_widget(spacer(12))

        self.senha = make_input("Digite sua senha para confirmar", password=True,
                                 on_enter_callback=self.desativar)
        self.msg   = msg_label()

        btn_desativar = make_btn("DESATIVAR MINHA CONTA  [Enter]", color=COR_PERIGO)
        btn_desativar.bind(on_press=self.desativar)

        dica = make_dica("Enter = confirmar   Esc = cancelar e voltar")

        for w in [self.senha, spacer(4), btn_desativar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        self.senha.text = ""
        Window.bind(on_key_down=self._on_key)
        self.senha.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "perfil"
            return True

    def desativar(self, *args):
        app   = App.get_running_app()
        senha = self.senha.text.strip()
        if not senha:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Digite sua senha."
            return
        ok, msg = db.desativar_conta(app.usuario_id, senha)
        if ok:
            app.usuario_id = app.usuario_nome = app.data_cadastro = None
            self.manager.current = "inicio"
        else:
            self.msg.color = COR_ERRO
            self.msg.text  = f"⚠  {msg}"
