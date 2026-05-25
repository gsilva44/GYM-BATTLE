from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.app import App
import database as db
from screens.auth_screens import (make_label, make_input, make_btn, make_link_btn,
                                   msg_label, form_layout, set_bg, spacer,
                                   COR_FUNDO, COR_AZUL, COR_AZUL_ESCURO,
                                   COR_TEXTO, COR_TEXTO2, COR_ERRO, COR_SUCESSO, COR_PERIGO)

DIAS = db.DIAS_SEMANA


def make_header(titulo, manager, destino):
    bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
    set_bg(bar, (0.07, 0.10, 0.16, 1))
    btn_v = make_link_btn("←")
    btn_v.size_hint_x = None; btn_v.width = 44
    btn_v.bind(on_press=lambda x: setattr(manager, "current", destino))
    bar.add_widget(btn_v)
    bar.add_widget(make_label(titulo, size=17, bold=True, halign="left"))
    return bar


class TelaPlanejamento(Screen):
    def on_enter(self):
        self.clear_widgets()
        app   = App.get_running_app()
        plano = db.get_planejamento_semana(app.usuario_id)

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)
        root.add_widget(make_header("Planejamento Semanal", self.manager, "principal"))

        scroll = ScrollView()
        layout = BoxLayout(orientation="vertical", padding=[16, 12], spacing=8,
                           size_hint_y=None)
        layout.bind(minimum_height=layout.setter("height"))
        set_bg(layout, COR_FUNDO)

        for dia in DIAS:
            grupo = plano.get(dia, "—")
            row   = BoxLayout(size_hint_y=None, height=54, spacing=12)
            row.add_widget(make_label(dia, size=14, bold=True, halign="left"))
            row.add_widget(make_label(grupo, size=13, color=(0.30, 0.65, 1.0, 1), halign="left"))
            btn_edit = Button(text="Ver/Editar", size_hint_x=None, width=96,
                              font_size=12, bold=True,
                              background_color=COR_AZUL_ESCURO,
                              background_normal="", color=COR_TEXTO)
            btn_edit.bind(on_press=lambda b, d=dia: self._abrir_dia(d))
            row.add_widget(btn_edit)
            layout.add_widget(row)

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)

    def _abrir_dia(self, dia):
        App.get_running_app().dia_selecionado = dia
        self.manager.current = "planejamento_dia"


class TelaPlanejamentoDia(Screen):
    def on_enter(self):
        self.clear_widgets()
        app = App.get_running_app()
        dia = getattr(app, "dia_selecionado", "Segunda")

        root = BoxLayout(orientation="vertical")
        set_bg(root, COR_FUNDO)
        root.add_widget(make_header(dia, self.manager, "planejamento"))

        scroll = ScrollView()
        layout = form_layout()

        plano = db.get_planejamento_dia(app.usuario_id, dia)
        if plano:
            layout.add_widget(make_label(f"Grupo: {plano['grupo']}", size=15,
                                          color=(0.30, 0.65, 1.0, 1), halign="left"))
            if plano["notas"]:
                layout.add_widget(make_label(f"Notas: {plano['notas']}", size=13,
                                              color=COR_TEXTO2, halign="left"))
            layout.add_widget(spacer(8))
            if plano["exercicios"]:
                layout.add_widget(make_label("Exercícios:", size=14, bold=True, halign="left"))
                for e in plano["exercicios"]:
                    layout.add_widget(make_label(
                        f"[{e['id']}]  {e['nome']}  —  {e['series']} séries",
                        size=13, color=COR_TEXTO, halign="left"))
            else:
                layout.add_widget(make_label("Nenhum exercício cadastrado.",
                                              size=13, color=COR_TEXTO2, halign="left"))
        else:
            layout.add_widget(make_label("Nenhum treino planejado para este dia.",
                                          size=13, color=COR_TEXTO2, halign="left"))

        layout.add_widget(spacer(12))

        for texto, destino in [
            ("✏️   Editar grupo/notas",  "editar_grupo"),
            ("➕   Adicionar exercício", "add_exercicio"),
            ("📝   Editar exercício",    "editar_exercicio"),
            ("🗑️   Remover exercício",   "remover_exercicio"),
        ]:
            btn = make_btn(texto, color=COR_AZUL)
            btn.bind(on_press=lambda b, d=destino: setattr(self.manager, "current", d))
            layout.add_widget(btn)

        scroll.add_widget(layout)
        root.add_widget(scroll)
        self.add_widget(root)


class TelaEditarGrupo(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        self._bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(self._bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "planejamento_dia"))
        self._bar.add_widget(btn_v)
        self._title_lbl = make_label("Editar grupo", size=17, bold=True, halign="left")
        self._bar.add_widget(self._title_lbl)
        outer.add_widget(self._bar)

        scroll = ScrollView()
        layout = form_layout()

        self.grupo = make_input("Grupo muscular (ex: Peito, Descanso)")
        self.notas = make_input("Notas (opcional)")
        self.msg   = msg_label()
        btn_salvar = make_btn("SALVAR")
        btn_salvar.bind(on_press=self.salvar)

        for w in [self.grupo, self.notas, spacer(4), btn_salvar, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def on_enter(self):
        app = App.get_running_app()
        self._title_lbl.text = f"Editar — {getattr(app, 'dia_selecionado', '')}"
        self.msg.text = ""

    def salvar(self, *args):
        app   = App.get_running_app()
        grupo = self.grupo.text.strip()
        if not grupo:
            self.msg.color = COR_ERRO
            self.msg.text  = "Informe o grupo muscular."
            return
        ok, msg = db.salvar_grupo_notas(app.usuario_id, app.dia_selecionado,
                                         grupo, self.notas.text.strip())
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.grupo.text = self.notas.text = ""


class TelaAddExercicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "planejamento_dia"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Adicionar Exercício", size=17, bold=True, halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        self.nome   = make_input("Nome do exercício")
        self.series = make_input("Número de séries")
        self.msg    = msg_label()
        btn_add = make_btn("ADICIONAR")
        btn_add.bind(on_press=self.adicionar)

        for w in [self.nome, self.series, spacer(4), btn_add, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def adicionar(self, *args):
        app    = App.get_running_app()
        nome   = self.nome.text.strip()
        series = self.series.text.strip()
        if not nome or not series:
            self.msg.color = COR_ERRO
            self.msg.text  = "Preencha todos os campos."
            return
        if not series.isdigit():
            self.msg.color = COR_ERRO
            self.msg.text  = "Séries deve ser um número."
            return
        ok, msg = db.adicionar_exercicio(app.usuario_id, app.dia_selecionado, nome, series)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.nome.text = self.series.text = ""

    def on_enter(self):
        self.msg.text = ""


class TelaEditarExercicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "planejamento_dia"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Editar Exercício", size=17, bold=True, halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        layout.add_widget(make_label("Deixe em branco para manter o valor atual.",
                                      size=12, color=COR_TEXTO2))
        layout.add_widget(spacer(8))

        self.ex_id  = make_input("ID do exercício")
        self.nome   = make_input("Novo nome (opcional)")
        self.series = make_input("Novas séries (opcional)")
        self.msg    = msg_label()
        btn_salvar = make_btn("SALVAR")
        btn_salvar.bind(on_press=self.salvar)

        for w in [self.ex_id, self.nome, self.series, spacer(4), btn_salvar, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def salvar(self, *args):
        app   = App.get_running_app()
        ex_id = self.ex_id.text.strip()
        if not ex_id:
            self.msg.color = COR_ERRO
            self.msg.text  = "Informe o ID."
            return
        ok, msg = db.editar_exercicio(app.usuario_id, ex_id,
                                       self.nome.text.strip() or None,
                                       self.series.text.strip() or None)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.ex_id.text = self.nome.text = self.series.text = ""

    def on_enter(self):
        self.msg.text = ""


class TelaRemoverExercicio(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical")
        set_bg(outer, COR_FUNDO)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[16, 8], spacing=8)
        set_bg(bar, (0.07, 0.10, 0.16, 1))
        btn_v = make_link_btn("←")
        btn_v.size_hint_x = None; btn_v.width = 44
        btn_v.bind(on_press=lambda x: setattr(self.manager, "current", "planejamento_dia"))
        bar.add_widget(btn_v)
        bar.add_widget(make_label("Remover Exercício", size=17, bold=True,
                                   color=(0.9, 0.3, 0.3, 1), halign="left"))
        outer.add_widget(bar)

        scroll = ScrollView()
        layout = form_layout()

        self.ex_id = make_input("ID do exercício para remover")
        self.msg   = msg_label()
        btn_remover = make_btn("REMOVER", color=COR_PERIGO)
        btn_remover.bind(on_press=self.remover)

        for w in [self.ex_id, spacer(4), btn_remover, self.msg]:
            layout.add_widget(w)

        scroll.add_widget(layout)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def remover(self, *args):
        app   = App.get_running_app()
        ex_id = self.ex_id.text.strip()
        if not ex_id:
            self.msg.color = COR_ERRO
            self.msg.text  = "Informe o ID."
            return
        ok, msg = db.remover_exercicio(app.usuario_id, ex_id)
        self.msg.color = COR_SUCESSO if ok else COR_ERRO
        self.msg.text  = msg
        if ok:
            self.ex_id.text = ""

    def on_enter(self):
        self.msg.text = ""