from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.core.window import Window
 
# Telas de autenticação
from screens.auth_screens import (
    TelaInicio, TelaLogin, TelaCadastro, TelaReativar
)
# Telas principais
from screens.main_screen import TelaPrincipal, TelaPresencas
# Telas de perfil
from screens.perfil_screen import (
    TelaPerfil, TelaEditarPerfil, TelaTrocarSenha,
    TelaTrocarEmail, TelaDesativarConta
)
# Telas de planejamento
from screens.planejamento_screen import (
    TelaPlanejamento, TelaPlanejamentoDia, TelaEditarGrupo,
    TelaAddExercicio, TelaEditarExercicio, TelaRemoverExercicio
)
 
# Cor de fundo escura em desktop
Window.clearcolor = (0.08, 0.08, 0.10, 1)
 
 
class GymBattleApp(App):
    # Estado global do usuário logado
    usuario_id    = None
    usuario_nome  = None
    data_cadastro = None
    dia_selecionado = "Segunda"
 
    def build(self):
        sm = ScreenManager(transition=FadeTransition(duration=0.15))
 
        # Registro de todas as telas
        telas = [
            # Auth
            TelaInicio(name="inicio"),
            TelaLogin(name="login"),
            TelaCadastro(name="cadastro"),
            TelaReativar(name="reativar"),
            # Principal
            TelaPrincipal(name="principal"),
            TelaPresencas(name="presencas"),
            # Perfil
            TelaPerfil(name="perfil"),
            TelaEditarPerfil(name="editar_perfil"),
            TelaTrocarSenha(name="trocar_senha"),
            TelaTrocarEmail(name="trocar_email"),
            TelaDesativarConta(name="desativar_conta"),
            # Planejamento
            TelaPlanejamento(name="planejamento"),
            TelaPlanejamentoDia(name="planejamento_dia"),
            TelaEditarGrupo(name="editar_grupo"),
            TelaAddExercicio(name="add_exercicio"),
            TelaEditarExercicio(name="editar_exercicio"),
            TelaRemoverExercicio(name="remover_exercicio"),
        ]
 
        for tela in telas:
            sm.add_widget(tela)
 
        sm.current = "inicio"
        return sm
 
 
if __name__ == "__main__":
    GymBattleApp().run()