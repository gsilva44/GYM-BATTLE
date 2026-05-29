from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.app import App
from kivy.core.window import Window
import database as db
from screens.auth_screens import (make_label, make_input, make_btn, make_link_btn,
                                   msg_label, form_layout, set_bg, spacer,
                                   make_header_bar, make_dica,
                                   COR_FUNDO, COR_AZUL, COR_AZUL_ESCURO,
                                   COR_TEXTO, COR_TEXTO2, COR_ERRO, COR_SUCESSO, COR_PERIGO)

DIAS = db.DIAS_SEMANA


class TelaPlanejamento(Screen):
    def on_enter(self):
        self.clear_widgets()
        Window.bind(on_key_down=self._on_key)
        app   = App.get_running_app()
        plano = db.get_planejamento_semana(app.usuario_id)

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)
        root.add_widget(make_header_bar("Planejamento Semanal", self, "principal"))

        scroll = ScrollView()
        layout = BoxLayout(orientation="vertical", padding=[16, 12], spacing=8,
                           size_hint_y=None)
        layout.bind(minimum_height=layout.setter("height"))
        set_bg(layout, COR_FUNDO)

        layout.add_widget(make_dica("Número = abrir dia   Esc = voltar"))
        layout.add_widget(spacer(4))

        for i, dia in enumerate(DIAS, 1):
            grupo = plano.get(dia, "—")
            row   = BoxLayout(size_hint_y=None, height=56, spacing=10)

            num_lbl = make_label(f"[{i}]", size=13, color=COR_TEXTO2, halign="left")
            num_lbl.size_hint_x = None
            num_lbl.width = 30

            dia_lbl = make_label(dia, size=14, bold=True, halign="left")
            dia_lbl.size_hint_x = None
            dia_lbl.width = 90

            grp_lbl = make_label(grupo, size=13,
                                  color=(0.30, 0.65, 1.0, 1) if grupo != "—" else COR_TEXTO2,
                                  halign="left")

            btn_edit = Button(
                text="Ver/Editar →",
                size_hint_x=None, width=110,
                font_size=12, bold=True,
                background_color=COR_AZUL_ESCURO,
                background_normal="", color=COR_TEXTO
            )
            btn_edit.bind(on_press=lambda b, d=dia: self._abrir_dia(d))

            row.add_widget(num_lbl)
            row.add_widget(dia_lbl)
            row.add_widget(grp_lbl)
            row.add_widget(btn_edit)
            layout.add_widget(row)

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "principal"
            return True
        if codepoint and codepoint.isdigit():
            idx = int(codepoint) - 1
            if 0 <= idx < len(DIAS):
                self._abrir_dia(DIAS[idx])
                return True

    def _abrir_dia(self, dia):
        App.get_running_app().dia_selecionado = dia
        self.manager.current = "planejamento_dia"


class TelaPlanejamentoDia(Screen):
    def on_enter(self):
        self.clear_widgets()
        Window.bind(on_key_down=self._on_key)
        app = App.get_running_app()
        dia = getattr(app, "dia_selecionado", "Segunda")

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)
        root.add_widget(make_header_bar(f"Treino — {dia}", self, "planejamento"))

        scroll = ScrollView()
        layout = form_layout()

        plano = db.get_planejamento_dia(app.usuario_id, dia)
        if plano:
            layout.add_widget(make_label(
                f"💪 Grupo: {plano['grupo']}", size=15,
                color=(0.30, 0.65, 1.0, 1), halign="left"))
            if plano["notas"]:
                layout.add_widget(make_label(
                    f"📝 Notas: {plano['notas']}", size=13,
                    color=COR_TEXTO2, halign="left"))
            layout.add_widget(spacer(8))

            if plano["exercicios"]:
                layout.add_widget(make_label("Exercícios:", size=14, bold=True, halign="left"))
                for e in plano["exercicios"]:
                    layout.add_widget(make_label(
                        f"  [{e['id']}]  {e['nome']}  —  {e['series']} séries",
                        size=13, color=COR_TEXTO, halign="left"))
            else:
                layout.add_widget(make_label("Nenhum exercício cadastrado ainda.",
                                              size=13, color=COR_TEXTO2, halign="left"))
        else:
            layout.add_widget(make_label("Nenhum treino planejado para este dia.",
                                          size=13, color=COR_TEXTO2, halign="left"))

        layout.add_widget(spacer(12))

        opcoes = [
            ("1", "✏️   Editar grupo/notas",  "editar_grupo"),
            ("2", "➕   Adicionar exercício", "add_exercicio"),
            ("3", "📝   Editar exercício",    "editar_exercicio"),
            ("4", "🗑️   Remover exercício",   "remover_exercicio"),
        ]
        for num, texto, destino in opcoes:
            btn = make_btn(f"[{num}]  {texto}", color=COR_AZUL)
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
            self.manager.current = "planejamento"
            return True
        mapa = {'1': "editar_grupo", '2': "add_exercicio",
                '3': "editar_exercicio", '4': "remover_exercicio"}
        if codepoint in mapa:
            self.manager.current = mapa[codepoint]
            return True


class TelaEditarGrupo(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Editar Grupo/Notas", self, "planejamento_dia"))

        scroll = ScrollView()
        layout = form_layout()

        self.grupo = make_input("Grupo muscular (ex: Peito, Descanso)")
        self.notas = make_input("Notas (opcional)", on_enter_callback=self.salvar)
        self.msg   = msg_label()

        btn_salvar = make_btn("SALVAR  [Enter]")
        btn_salvar.bind(on_press=self.salvar)

        dica = make_dica("Tab = próximo campo   Enter = salvar   Esc = voltar")

        for w in [self.grupo, self.notas, spacer(4), btn_salvar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.grupo.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "planejamento_dia"
            return True
        if key == 9:
            if self.grupo.focus:
                self.notas.focus = True
            else:
                self.grupo.focus = True
            return True

    def salvar(self, *args):
        app   = App.get_running_app()
        grupo = self.grupo.text.strip()
        if not grupo:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Informe o grupo muscular."
            return
        ok, msg = db.salvar_grupo_notas(
            app.usuario_id, app.dia_selecionado,
            grupo, self.notas.text.strip()
        )
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.grupo.text = self.notas.text = ""


class TelaAddExercicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Adicionar Exercício", self, "planejamento_dia"))

        scroll = ScrollView()
        layout = form_layout()

        self.nome   = make_input("Nome do exercício")
        self.series = make_input("Número de séries", on_enter_callback=self.adicionar)
        self.msg    = msg_label()

        btn_add = make_btn("ADICIONAR  [Enter]")
        btn_add.bind(on_press=self.adicionar)

        dica = make_dica("Tab = próximo campo   Enter = adicionar   Esc = voltar")

        for w in [self.nome, self.series, spacer(4), btn_add, self.msg, dica]:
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
            self.manager.current = "planejamento_dia"
            return True
        if key == 9:
            if self.nome.focus:
                self.series.focus = True
            else:
                self.nome.focus = True
            return True

    def adicionar(self, *args):
        app    = App.get_running_app()
        nome   = self.nome.text.strip()
        series = self.series.text.strip()
        if not nome or not series:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Preencha todos os campos."
            return
        if not series.isdigit():
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Séries deve ser um número."
            return
        ok, msg = db.adicionar_exercicio(app.usuario_id, app.dia_selecionado, nome, series)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.nome.text = self.series.text = ""
            self.nome.focus = True


class TelaEditarExercicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Editar Exercício", self, "planejamento_dia"))

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Deixe em branco para manter o valor atual.",
                                      size=12, color=COR_TEXTO2))
        layout.add_widget(spacer(8))

        self.ex_id  = make_input("ID do exercício (veja na tela do dia)")
        self.nome   = make_input("Novo nome (opcional)")
        self.series = make_input("Novas séries (opcional)", on_enter_callback=self.salvar)
        self.msg    = msg_label()

        btn_salvar = make_btn("SALVAR  [Enter]")
        btn_salvar.bind(on_press=self.salvar)

        dica = make_dica("Tab = próximo campo   Enter = salvar   Esc = voltar")

        for w in [self.ex_id, self.nome, self.series, spacer(4), btn_salvar, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.ex_id.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "planejamento_dia"
            return True
        campos = [self.ex_id, self.nome, self.series]
        if key == 9:
            for i, c in enumerate(campos):
                if c.focus:
                    campos[(i + 1) % len(campos)].focus = True
                    return True
            campos[0].focus = True
            return True

    def salvar(self, *args):
        app   = App.get_running_app()
        ex_id = self.ex_id.text.strip()
        if not ex_id:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Informe o ID do exercício."
            return
        ok, msg = db.editar_exercicio(app.usuario_id, ex_id,
                                       self.nome.text.strip() or None,
                                       self.series.text.strip() or None)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.ex_id.text = self.nome.text = self.series.text = ""


class TelaRemoverExercicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)
        outer.add_widget(make_header_bar("Remover Exercício", self, "planejamento_dia"))

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("⚠  Esta ação não pode ser desfeita.",
                                      size=13, color=(0.9, 0.5, 0.2, 1)))
        layout.add_widget(spacer(8))

        self.ex_id = make_input("ID do exercício para remover",
                                 on_enter_callback=self.remover)
        self.msg   = msg_label()

        btn_remover = make_btn("REMOVER  [Enter]", color=COR_PERIGO)
        btn_remover.bind(on_press=self.remover)

        dica = make_dica("Enter = confirmar   Esc = cancelar e voltar")

        for w in [self.ex_id, spacer(4), btn_remover, self.msg, dica]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        self.msg.text = ""
        Window.bind(on_key_down=self._on_key)
        self.ex_id.focus = True

    def on_leave(self):
        Window.unbind(on_key_down=self._on_key)

    def _on_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = "planejamento_dia"
            return True

    def remover(self, *args):
        app   = App.get_running_app()
        ex_id = self.ex_id.text.strip()
        if not ex_id:
            self.msg.color = COR_ERRO
            self.msg.text  = "⚠  Informe o ID do exercício."
            return
        ok, msg = db.remover_exercicio(app.usuario_id, ex_id)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = ("✅  " if ok else "⚠  ") + msg
        if ok:
            self.ex_id.text = ""
