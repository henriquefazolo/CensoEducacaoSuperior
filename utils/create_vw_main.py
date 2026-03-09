import sqlite3


def create_vw_main():
    db_path = '../database.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("🔄 Refatorando View 'vw_main' para consolidação de nomes...")

    # 1. Remove a view antiga
    cursor.execute("DROP VIEW IF EXISTS vw_main")

    # 2. SQL com CTE (Common Table Expression) para capturar o nome mais recente
    sql = """
    CREATE VIEW vw_main AS
    WITH IES_Recente AS (
        SELECT 
            CO_IES, 
            NO_IES, 
            SG_IES,
            ROW_NUMBER() OVER (PARTITION BY CO_IES ORDER BY NU_ANO_CENSO DESC) as rn
        FROM cadastro_ies
    )
    SELECT 
        -- Aqui pegamos o nome consolidado (o mais atual)
        ir.NO_IES,
        ir.SG_IES,

        -- Colunas da Tabela Cursos (t1)
        t1.NU_ANO_CENSO,
        t1.NO_UF,
        t1.NO_MUNICIPIO,
        t1.TP_ORGANIZACAO_ACADEMICA,
        t1.TP_REDE,
        t1.CO_IES,
        t1.NO_CINE_ROTULO,
        t1.NO_CINE_AREA_GERAL,
        t1.NO_CINE_AREA_ESPECIFICA,
        t1.NO_CINE_AREA_DETALHADA,
        t1.TP_GRAU_ACADEMICO,
        t1.IN_GRATUITO,
        t1.TP_MODALIDADE_ENSINO,
        t1.TP_NIVEL_ACADEMICO,

        -- Vagas e Inscritos
        t1.QT_VG_TOTAL,
        t1.QT_VG_TOTAL_DIURNO,
        t1.QT_VG_TOTAL_NOTURNO,
        t1.QT_VG_TOTAL_EAD,
        t1.QT_VG_NOVA,
        t1.QT_VG_PROC_SELETIVO,
        t1.QT_VG_REMANESC,
        t1.QT_VG_PROG_ESPECIAL,
        t1.QT_INSCRITO_TOTAL,
        t1.QT_INSCRITO_TOTAL_DIURNO,
        t1.QT_INSCRITO_TOTAL_NOTURNO,
        t1.QT_INSCRITO_TOTAL_EAD,
        t1.QT_INSC_VG_NOVA,
        t1.QT_INSC_PROC_SELETIVO,
        t1.QT_INSC_VG_REMANESC,
        t1.QT_INSC_VG_PROG_ESPECIAL,

        -- Ingressantes, Matrículas e Concluintes (Resumido para o exemplo)
        t1.QT_ING, t1.QT_ING_FEM, t1.QT_ING_MASC, t1.QT_MAT, t1.QT_MAT_FEM, t1.QT_MAT_MASC,
        t1.QT_CONC, t1.QT_CONC_FEM, t1.QT_CONC_MASC,

        -- Etnias (Matrículas)
        t1.QT_MAT_BRANCA, t1.QT_MAT_PRETA, t1.QT_MAT_PARDA, t1.QT_MAT_AMARELA, t1.QT_MAT_INDIGENA, t1.QT_MAT_CORND,

        -- Turnos (Matrículas)
        t1.QT_MAT_DIURNO, t1.QT_MAT_NOTURNO,

        -- Deficiência (PCD)
        t1.QT_ALUNO_DEFICIENTE, t1.QT_MAT_DEFICIENTE,

        -- Situação de Vínculo
        t1.QT_SIT_TRANCADA, t1.QT_SIT_DESVINCULADO, t1.QT_SIT_TRANSFERIDO, t1.QT_SIT_FALECIDO

    FROM cadastro_cursos t1
    INNER JOIN IES_Recente ir 
        ON t1.CO_IES = ir.CO_IES 
    WHERE ir.rn = 1  -- Filtra para usar apenas o nome do último ano disponível
    """

    try:
        cursor.execute(sql)
        conn.commit()
        print("✅ View 'vw_main' consolidada com sucesso!")
        print("💡 Agora todas as IES usarão seus nomes mais recentes em todos os anos.")
    except Exception as e:
        print(f"❌ Erro ao criar view: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    create_vw_main()