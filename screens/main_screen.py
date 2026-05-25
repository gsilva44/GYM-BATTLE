from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.app import App
import database as db
from screens.auth_screens import make_label, make_btn, make_link_btn, form_layout


# ==========================================
#   TELA PRINCIPAL
# ==========================================

class TelaPrincipal(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._built = False

    def on_enter(self):
        self.clear_widgets()
        app  = App.get_running_app()
        nome = getattr(app, "usuario_nome", "Atleta")

        root = BoxLayout(orientation="vertical", padding=[24, 40, 24, 24], spacing=14)

        root.add_widget(make_label(f"Olá, {nome}! 👋", size=22, bold=True))
        root.add_widget(make_label("GYM BATTLE", size=13, color=(0.4, 0.8, 0.6, 1)))
        root.add_widget(Label(size_hint_y=None, height=10))

        streak = db.calcular_streak(app.usuario_id)
        root.add_widget(make_label(f"🔥 Streak: {streak} dia(s)", size=16, color=(1, 0.75, 0.3, 1)))
        root.add_widget(Label(size_hint_y=None, height=10))

        botoes = [
            ("👤  Meu Perfil",           "perfil"),
            ("📅  Planejamento Semanal", "planejamento"),
            ("📋  Minhas Presenças",     "presencas"),
            ("✅  Treinei Hoje!",         None),
            ("🚪  Sair",                  "logout"),
        ]

        for texto, destino in botoes:
            cor = (0.2, 0.75, 0.5, 1)
            if destino == "logout":
                cor = (0.35, 0.18, 0.18, 1)
            elif destino is None:
                cor = (0.15, 0.55, 0.85, 1)

            btn = make_btn(texto, color=cor)
            btn._destino = destino

            if destino == "logout":
                btn.bind(on_press=self.fazer_logout)
            elif destino is None:
                btn.bind(on_press=self.marcar_presenca)
            else:
                btn.bind(on_press=lambda b, d=destino: setattr(self.manager, "current", d))

            root.add_widget(btn)

        self.msg = Label(text="", font_size=13, size_hint_y=None, height=28,
                         color=(0.4, 0.85, 0.6, 1))
        root.add_widget(self.msg)

        self.add_widget(root)

    def marcar_presenca(self, *args):
        app = App.get_running_app()
        ok, resultado = db.marcar_presenca(app.usuario_id)
        if ok:
            self.msg.color = (0.4, 0.85, 0.6, 1)
            self.msg.text  = f"✅ Presença marcada! Streak: {resultado} dia(s)!"
            self.on_enter()
        else:
            self.msg.color = (1, 0.75, 0.3, 1)
            self.msg.text  = resultado

    def fazer_logout(self, *args):
        app = App.get_running_app()
        app.usuario_id    = None
        app.usuario_nome  = None
        app.data_cadastro = None
        self.manager.current = "inicio"


# ==========================================
#   TELA DE PRESENÇAS
# ==========================================

class TelaPresencas(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_enter(self):
        self.clear_widgets()
        app = App.get_running_app()

        root = BoxLayout(orientation="vertical")

        header = BoxLayout(size_hint_y=None, height=56, padding=[16, 8],
                           spacing=12)
        btn_voltar = make_link_btn("←")
        btn_voltar.size_hint_x = None
        btn_voltar.width = 44
        btn_voltar.bind(on_press=lambda x: setattr(self.manager, "current", "principal"))
        header.add_widget(btn_voltar)
        header.add_widget(make_label("Minhas Presenças", size=18, bold=True, halign="left"))
        root.add_widget(header)

        scroll = ScrollView()
        layout = BoxLayout(orientation="vertical", padding=[16, 8], spacing=6,
                           size_hint_y=None)
        layout.bind(minimum_height=layout.setter("height"))

        registros = db.ver_presencas(app.usuario_id, app.data_cadastro)
        for r in reversed(registros):
            icone = "✅" if r["presente"] else "❌"
            data_str = r["data"].strftime("%d/%m/%Y")
            cor = (0.7, 1, 0.7, 1) if r["presente"] else (1, 0.5, 0.5, 1)
            row = make_label(f"{icone}  {data_str}", size=14, color=cor, halign="left")
            layout.add_widget(row)

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)