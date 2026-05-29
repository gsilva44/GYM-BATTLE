from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.app import App
from kivy.core.window import Window
import database as db
from screens.auth_screens import (make_label, make_btn, make_link_btn,
                                   form_layout, set_bg, spacer, make_header_bar,
                                   make_dica, COR_FUNDO, COR_TEXTO)


# ==========================================
#   TELA PRINCIPAL
# ==========================================

class TelaPrincipal(Screen):
    def on_enter(self):
        self.clear_widgets()
        Window.bind(on_key_down=self._on_key)
        app  = App.get_running_app()
        nome = getattr(app, "usuario_nome", "Atleta")

        root = BoxLayout(orientation="vertical", padding=[24, 40, 24, 24], spacing=12)
        set_bg(root, COR_FUNDO)

        root.add_widget(make_label(f"Olá, {nome}! 👋", size=22, bold=True))
        root.add_widget(make_label("GYM BATTLE", size=13, color=(0.4, 0.8, 0.6, 1)))
        root.add_widget(spacer(6))

        streak = db.calcular_streak(app.usuario_id)
        root.add_widget(make_label(f"🔥 Streak: {streak} dia(s)", size=16, color=(1, 0.75, 0.3, 1)))
        root.add_widget(spacer(6))

        botoes = [
            ("1", "👤  Meu Perfil",           "perfil",       (0.10, 0.35, 0.65, 1)),
            ("2", "📅  Planejamento Semanal", "planejamento", (0.10, 0.35, 0.65, 1)),
            ("3", "📋  Minhas Presenças",     "presencas",    (0.10, 0.35, 0.65, 1)),
            ("4", "✅  Treinei Hoje!",         None,           (0.10, 0.55, 0.30, 1)),
            ("5", "🚪  Sair",                  "logout",       (0.40, 0.10, 0.10, 1)),
        ]

        self._btns = {}
        for num, texto, destino, cor in botoes:
            btn = make_btn(f"[{num}]  {texto}", color=cor)
            self._btns[num] = (btn, destino)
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

        dica = make_dica("1-5 = atalhos de teclado")
        root.add_widget(dica)

        self.add_widget(root)

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        mapa = {
            '1': "perfil",
            '2': "planejamento",
            '3': "presencas",
            '4': None,   # marcar presença
            '5': "logout",
        }
        if codepoint in mapa:
            destino = mapa[codepoint]
            if destino == "logout":
                self.fazer_logout()
            elif destino is None:
                self.marcar_presenca()
            else:
                self.manager.current = destino
            return True

    def marcar_presenca(self, *args):
        app = App.get_running_app()
        ok, resultado = db.marcar_presenca(app.usuario_id)
        if ok:
            self.msg.color = (0.4, 0.85, 0.6, 1)
            self.msg.text  = f"✅ Presença marcada! Streak: {resultado} dia(s)!"
            self.on_enter()
        else:
            self.msg.color = (1, 0.75, 0.3, 1)
            self.msg.text  = f"⚠  {resultado}"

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
    def on_enter(self):
        self.clear_widgets()
        Window.bind(on_key_down=self._on_key)
        app = App.get_running_app()

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)
        root.add_widget(make_header_bar("Minhas Presenças", self, "principal"))

        scroll = ScrollView()
        layout = BoxLayout(orientation="vertical", padding=[16, 8], spacing=6,
                           size_hint_y=None)
        layout.bind(minimum_height=layout.setter("height"))
        set_bg(layout, COR_FUNDO)

        registros = db.ver_presencas(app.usuario_id, app.data_cadastro)
        total     = len(registros)
        presentes = sum(1 for r in registros if r["presente"])

        # Resumo no topo
        layout.add_widget(make_label(
            f"Total: {total} dias   ✅ {presentes} presentes   ❌ {total - presentes} faltas",
            size=13, color=(0.6, 0.75, 1.0, 1)
        ))
        layout.add_widget(spacer(8))

        for r in reversed(registros):
            icone    = "✅" if r["presente"] else "❌"
            data_str = r["data"].strftime("%d/%m/%Y  (%A)").replace(
                "Monday","Segunda").replace("Tuesday","Terça").replace(
                "Wednesday","Quarta").replace("Thursday","Quinta").replace(
                "Friday","Sexta").replace("Saturday","Sábado").replace("Sunday","Domingo")
            cor = (0.7, 1, 0.7, 1) if r["presente"] else (1, 0.5, 0.5, 1)
            row = make_label(f"{icone}  {data_str}", size=14, color=cor, halign="left")
            layout.add_widget(row)

        layout.add_widget(spacer(8))
        layout.add_widget(make_dica("Esc = voltar"))

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "principal"
            return True
