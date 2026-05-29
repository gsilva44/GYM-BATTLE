import pymysql
from datetime import date, timedelta
 
 
# ==========================================
#   CONEXÃO
# ==========================================
 
def conectar():
    return pymysql.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="#Wandyck23",
        database="gym_battle"
    )
 
 
# ==========================================
#   CADASTRO E LOGIN
# ==========================================
 
def cadastrar(nome, email, senha):
    """Retorna (True, mensagem) ou (False, mensagem)."""
    conexao = conectar()
    cursor  = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO tbl_usuarios (nome_usuario, email_usuario, senha_usuario) VALUES (%s, %s, %s)",
            (nome, email, senha)
        )
        conexao.commit()
        return True, "Cadastro realizado com sucesso!"
    except Exception as e:
        return False, f"Erro ao cadastrar: {e}"
    finally:
        cursor.close()
        conexao.close()
 
 
def login(email, senha):
    """Retorna (usuario_id, nome, data_cadastro) ou (None, None, None)."""
    conexao = conectar()
    cursor  = conexao.cursor()
    cursor.execute(
        "SELECT id_usuario, nome_usuario, ativo, criado_em FROM tbl_usuarios WHERE email_usuario = %s AND senha_usuario = %s",
        (email, senha)
    )
    resultado = cursor.fetchone()
    cursor.close()
    conexao.close()
 
    if not resultado:
        return None, None, None, "Email ou senha incorretos."
    if resultado[2] == 0:
        return None, None, None, "Essa conta está inativa."
    return resultado[0], resultado[1], resultado[3], None
 
 
def reativar_conta(email, senha):
    """Retorna (True, mensagem) ou (False, mensagem)."""
    conexao = conectar()
    cursor  = conexao.cursor()
    cursor.execute(
        "SELECT id_usuario, ativo FROM tbl_usuarios WHERE email_usuario = %s AND senha_usuario = %s",
        (email, senha)
    )
    resultado = cursor.fetchone()
    if not resultado:
        cursor.close(); conexao.close()
        return False, "Email ou senha incorretos."
    if resultado[1] == 1:
        cursor.close(); conexao.close()
        return False, "Essa conta já está ativa!"
    cursor.execute("UPDATE tbl_usuarios SET ativo = 1 WHERE id_usuario = %s", (resultado[0],))
    conexao.commit()
    cursor.close(); conexao.close()
    return True, "Conta reativada! Faça login para continuar."
 
 
# ==========================================
#   PERFIL
# ==========================================
 
def ver_perfil(usuario_id):
    """Retorna dict com dados do usuário ou None."""
    conexao = conectar()
    cursor  = conexao.cursor()
    cursor.execute(
        "SELECT nome_usuario, email_usuario, altura, peso, idade, objetivo, streak FROM tbl_usuarios WHERE id_usuario = %s",
        (usuario_id,)
    )
    u = cursor.fetchone()
    cursor.close(); conexao.close()
    if not u:
        return None
    return {
        "nome":    u[0],
        "email":   u[1],
        "altura":  u[2],
        "peso":    u[3],
        "idade":   u[4],
        "objetivo": u[5],
        "streak":  u[6],
    }
 
 
def editar_perfil(usuario_id, altura=None, peso=None, idade=None, objetivo=None):
    """Retorna (True, mensagem) ou (False, mensagem)."""
    campos  = []
    valores = []
    if altura:
        campos.append("altura = %s");   valores.append(float(altura))
    if peso:
        campos.append("peso = %s");     valores.append(float(peso))
    if idade:
        campos.append("idade = %s");    valores.append(int(idade))
    if objetivo:
        campos.append("objetivo = %s"); valores.append(objetivo)
    if not campos:
        return False, "Nenhuma alteração feita."
    valores.append(usuario_id)
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(f"UPDATE tbl_usuarios SET {', '.join(campos)} WHERE id_usuario = %s", valores)
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Perfil atualizado com sucesso!"
 
 
def trocar_senha(usuario_id, senha_atual, nova_senha):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id_usuario FROM tbl_usuarios WHERE id_usuario = %s AND senha_usuario = %s",
        (usuario_id, senha_atual)
    )
    if not cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Senha atual incorreta."
    cursor.execute(
        "UPDATE tbl_usuarios SET senha_usuario = %s WHERE id_usuario = %s",
        (nova_senha, usuario_id)
    )
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Senha alterada com sucesso!"
 
 
def trocar_email(usuario_id, senha, novo_email):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id_usuario FROM tbl_usuarios WHERE id_usuario = %s AND senha_usuario = %s",
        (usuario_id, senha)
    )
    if not cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Senha incorreta."
    cursor.execute("SELECT id_usuario FROM tbl_usuarios WHERE email_usuario = %s", (novo_email,))
    if cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Esse email já está em uso."
    cursor.execute(
        "UPDATE tbl_usuarios SET email_usuario = %s WHERE id_usuario = %s",
        (novo_email, usuario_id)
    )
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Email alterado com sucesso!"
 
 
def desativar_conta(usuario_id, senha):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id_usuario FROM tbl_usuarios WHERE id_usuario = %s AND senha_usuario = %s",
        (usuario_id, senha)
    )
    if not cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Senha incorreta."
    cursor.execute("DELETE FROM tbl_presencas WHERE usuario_id = %s", (usuario_id,))
    cursor.execute("""
        DELETE tbl_planejamento_exercicios FROM tbl_planejamento_exercicios
        INNER JOIN tbl_planejamento ON tbl_planejamento_exercicios.planejamento_id = tbl_planejamento.id
        WHERE tbl_planejamento.usuario_id = %s
    """, (usuario_id,))
    cursor.execute("DELETE FROM tbl_planejamento WHERE usuario_id = %s", (usuario_id,))
    cursor.execute(
        "UPDATE tbl_usuarios SET ativo = 0, streak = 0, altura = NULL, peso = NULL, idade = NULL, objetivo = NULL WHERE id_usuario = %s",
        (usuario_id,)
    )
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Conta desativada. Dados apagados."
 
 
# ==========================================
#   PRESENÇA E STREAK
# ==========================================
 
def calcular_streak(usuario_id):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT DISTINCT data FROM tbl_presencas WHERE usuario_id = %s ORDER BY data DESC",
        (usuario_id,)
    )
    datas = [row[0] for row in cursor.fetchall()]
    cursor.close(); conexao.close()
    if not datas:
        return 0
    streak = 0
    hoje   = date.today()
    for i, d in enumerate(datas):
        if d == hoje - timedelta(days=i):
            streak += 1
        else:
            break
    return streak
 
 
def atualizar_streak(usuario_id):
    streak  = calcular_streak(usuario_id)
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute("UPDATE tbl_usuarios SET streak = %s WHERE id_usuario = %s", (streak, usuario_id))
    conexao.commit(); cursor.close(); conexao.close()
    return streak
 
 
def marcar_presenca(usuario_id):
    """Retorna (True, streak) ou (False, mensagem)."""
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id FROM tbl_presencas WHERE usuario_id = %s AND data = %s",
        (usuario_id, date.today())
    )
    if cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Você já marcou presença hoje!"
    cursor.execute(
        "INSERT INTO tbl_presencas (usuario_id, data) VALUES (%s, %s)",
        (usuario_id, date.today())
    )
    conexao.commit(); cursor.close(); conexao.close()
    streak = atualizar_streak(usuario_id)
    return True, streak
 
 
def ver_presencas(usuario_id, data_cadastro):
    """Retorna lista de dicts {data, presente}."""
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute("SELECT data FROM tbl_presencas WHERE usuario_id = %s", (usuario_id,))
    presencas = set(row[0] for row in cursor.fetchall())
    cursor.close(); conexao.close()
 
    if isinstance(data_cadastro, str):
        inicio = date.fromisoformat(data_cadastro[:10])
    else:
        inicio = data_cadastro.date() if hasattr(data_cadastro, 'date') else data_cadastro
 
    hoje    = date.today()
    delta   = (hoje - inicio).days
    result  = []
    for i in range(delta + 1):
        dia = inicio + timedelta(days=i)
        result.append({"data": dia, "presente": dia in presencas})
    return result
 
 
# ==========================================
#   PLANEJAMENTO SEMANAL
# ==========================================
 
DIAS_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
 
 
def get_planejamento_semana(usuario_id):
    """Retorna dict {dia: grupo_muscular} para todos os dias."""
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT dia_semana, grupo_muscular FROM tbl_planejamento WHERE usuario_id = %s",
        (usuario_id,)
    )
    rows = cursor.fetchall()
    cursor.close(); conexao.close()
    plano = {dia: "—" for dia in DIAS_SEMANA}
    for row in rows:
        plano[row[0]] = row[1] or "—"
    return plano
 
 
def get_planejamento_dia(usuario_id, dia):
    """Retorna dict com grupo, notas e lista de exercicios, ou None."""
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id, grupo_muscular, notas FROM tbl_planejamento WHERE usuario_id = %s AND dia_semana = %s",
        (usuario_id, dia)
    )
    plano = cursor.fetchone()
    if not plano:
        cursor.close(); conexao.close()
        return None
    cursor.execute(
        "SELECT id, nome, series FROM tbl_planejamento_exercicios WHERE planejamento_id = %s",
        (plano[0],)
    )
    exercicios = [{"id": e[0], "nome": e[1], "series": e[2]} for e in cursor.fetchall()]
    cursor.close(); conexao.close()
    return {"id": plano[0], "grupo": plano[1], "notas": plano[2], "exercicios": exercicios}
 
 
def salvar_grupo_notas(usuario_id, dia, grupo, notas):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id FROM tbl_planejamento WHERE usuario_id = %s AND dia_semana = %s",
        (usuario_id, dia)
    )
    plano = cursor.fetchone()
    if plano:
        cursor.execute(
            "UPDATE tbl_planejamento SET grupo_muscular = %s, notas = %s WHERE id = %s",
            (grupo, notas, plano[0])
        )
    else:
        cursor.execute(
            "INSERT INTO tbl_planejamento (usuario_id, dia_semana, grupo_muscular, notas) VALUES (%s, %s, %s, %s)",
            (usuario_id, dia, grupo, notas)
        )
    conexao.commit(); cursor.close(); conexao.close()
    return True, f"{dia} atualizado!"
 
 
def adicionar_exercicio(usuario_id, dia, nome, series):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        "SELECT id FROM tbl_planejamento WHERE usuario_id = %s AND dia_semana = %s",
        (usuario_id, dia)
    )
    plano = cursor.fetchone()
    if not plano:
        cursor.close(); conexao.close()
        return False, "Defina primeiro o grupo muscular do dia."
    cursor.execute(
        "INSERT INTO tbl_planejamento_exercicios (planejamento_id, nome, series) VALUES (%s, %s, %s)",
        (plano[0], nome, int(series))
    )
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Exercício adicionado!"
 
 
def editar_exercicio(usuario_id, exercicio_id, nome=None, series=None):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        """SELECT tbl_planejamento_exercicios.id FROM tbl_planejamento_exercicios
           INNER JOIN tbl_planejamento ON tbl_planejamento_exercicios.planejamento_id = tbl_planejamento.id
           WHERE tbl_planejamento_exercicios.id = %s AND tbl_planejamento.usuario_id = %s""",
        (exercicio_id, usuario_id)
    )
    if not cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Exercício não encontrado."
    campos = []; valores = []
    if nome:
        campos.append("nome = %s");   valores.append(nome)
    if series:
        campos.append("series = %s"); valores.append(int(series))
    if not campos:
        cursor.close(); conexao.close()
        return False, "Nenhuma alteração feita."
    valores.append(exercicio_id)
    cursor.execute(f"UPDATE tbl_planejamento_exercicios SET {', '.join(campos)} WHERE id = %s", valores)
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Exercício atualizado!"
 
 
def remover_exercicio(usuario_id, exercicio_id):
    conexao = conectar(); cursor = conexao.cursor()
    cursor.execute(
        """SELECT tbl_planejamento_exercicios.id FROM tbl_planejamento_exercicios
           INNER JOIN tbl_planejamento ON tbl_planejamento_exercicios.planejamento_id = tbl_planejamento.id
           WHERE tbl_planejamento_exercicios.id = %s AND tbl_planejamento.usuario_id = %s""",
        (exercicio_id, usuario_id)
    )
    if not cursor.fetchone():
        cursor.close(); conexao.close()
        return False, "Exercício não encontrado."
    cursor.execute("DELETE FROM tbl_planejamento_exercicios WHERE id = %s", (exercicio_id,))
    conexao.commit(); cursor.close(); conexao.close()
    return True, "Exercício removido!"
def limpar_dia(usuario_id, dia):
    """Remove grupo, notas e todos os exercícios de um dia."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT id FROM tbl_planejamento WHERE usuario_id = %s AND dia_semana = %s",
        (usuario_id, dia)
    )
    plano = cursor.fetchone()

    if not plano:
        cursor.close(); conexao.close()
        return False, "Esse dia não tem treino para limpar."

    cursor.execute(
        "DELETE FROM tbl_planejamento_exercicios WHERE planejamento_id = %s",
        (plano[0],)
    )
    cursor.execute(
        "DELETE FROM tbl_planejamento WHERE id = %s",
        (plano[0],)
    )

    conexao.commit()
    cursor.close(); conexao.close()
    return True, f"{dia} limpo com sucesso!"