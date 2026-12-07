import os
from flask import Flask, render_template, abort
import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')

APP = Flask(__name__, template_folder=TEMPLATE_DIR)

# ==============================================================================
# 1. PÁGINA DE ENTRADA (/)
# ==============================================================================

@APP.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html lang="pt">
    <head>
        <meta charset="UTF-8">
        <title>Base de Dados - Ensino Superior</title>
    </head>
    <body>
        <h1>Exploração da Base de Dados</h1>
        
        <h2>Tabelas (Entidades)</h2>
        <ul>
            <li><a href="/cursos">Cursos</a></li>
            <li><a href="/unidades_org">Unidades Orgânicas</a></li>
            <li><a href="/estabelecimentos">Estabelecimentos</a></li>
            <li><a href="/municipios">Municípios</a></li>
            <li><a href="/distritos">Distritos</a></li>
            <li><a href="/areas_detalhadas">Áreas Detalhadas</a></li>
            <li><a href="/areas_especificas">Áreas Específicas</a></li>
            <li><a href="/areas_formacao">Áreas de Formação</a></li>
        </ul>

        <h2>Consultas SQL (Interrogações)</h2>
        <ul>
            <li><a href="/1">1 - Nome do curso e ciclo de estudos</a></li>
            <li><a href="/2">2 - Cursos com mais de 500 alunos</a></li>
            <li><a href="/3">3 - Cursos com mais de 70% de mulheres</a></li>
            <li><a href="/4">4 - Cursos de Matemática no regime público</a></li>
            <li><a href="/5">5 - Cursos com mais de 200 estudantes estrangeiros</a></li>
            <li><a href="/6">6 - Cursos de Artes e humanidades em 2019/2020</a></li>
            <li><a href="/7">7 - Cursos de Engenharia com mais de 20% de bolseiros</a></li>
            <li><a href="/8">8 - Total de cursos e alunos por estabelecimento</a></li>
            <li><a href="/9">9 - Cursos de áreas onde todos têm menos de 100 estrangeiros</a></li>
            <li><a href="/10">10 - Percentagem de estrangeiros por curso (> 100 alunos)</a></li>
        </ul>
    </body>
    </html>
    """

# ==============================================================================
# 2. ENDPOINTS DE TABELAS (/T e /T/k) COM SQL PARAMETRIZADO
# ==============================================================================

# --- CURSO ---
@APP.route('/cursos')
def listar_cursos():
    data = db.execute("""
        SELECT C.*, U.UnidadeOrg, AD.AreaDetalhada
        FROM CURSO C
        LEFT JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        LEFT JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        ORDER BY C.Curso ASC
    """).fetchall()
    return render_template('cursos.html', data=data)

@APP.route('/cursos/<codigo>')
def detalhe_curso(codigo):
    curso = db.execute("""
        SELECT C.*, U.UnidadeOrg, E.CodigoEst, E.Estabelecimento, AD.AreaDetalhada
        FROM CURSO C
        LEFT JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        LEFT JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        LEFT JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        WHERE C.CodigoCurso = ?
    """, [codigo]).fetchone()
    if curso is None:
        abort(404)
    return render_template('curso_detalhe.html', curso=curso)


# --- UNIDADE_ORG ---
@APP.route('/unidades_org')
def listar_unidades_org():
    data = db.execute("""
        SELECT U.*, E.Estabelecimento, M.Municipio
        FROM UNIDADE_ORG U
        LEFT JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        LEFT JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        ORDER BY U.UnidadeOrg ASC
    """).fetchall()
    return render_template('unidades_org.html', data=data)

@APP.route('/unidades_org/<codigo>')
def detalhe_unidade_org(codigo):
    uo = db.execute("""
        SELECT U.*, E.Estabelecimento, M.Municipio
        FROM UNIDADE_ORG U
        LEFT JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        LEFT JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        WHERE U.CodigoUO = ?
    """, [codigo]).fetchone()
    if uo is None:
        abort(404)
    cursos = db.execute("""
        SELECT CodigoCurso, Curso, Ciclo
        FROM CURSO
        WHERE CodigoUO = ?
        ORDER BY Curso ASC
    """, [codigo]).fetchall()
    return render_template('unidade_org_detalhe.html', uo=uo, cursos=cursos)


# --- ESTABELECIMENTO ---
@APP.route('/estabelecimentos')
def listar_estabelecimentos():
    data = db.execute("""
        SELECT *
        FROM ESTABELECIMENTO
        ORDER BY Estabelecimento ASC
    """).fetchall()
    return render_template('estabelecimentos.html', data=data)

@APP.route('/estabelecimentos/<codigo>')
def detalhe_estabelecimento(codigo):
    est = db.execute("""
        SELECT *
        FROM ESTABELECIMENTO
        WHERE CodigoEst = ?
    """, [codigo]).fetchone()
    if est is None:
        abort(404)
    unidades = db.execute("""
        SELECT CodigoUO, UnidadeOrg
        FROM UNIDADE_ORG
        WHERE CodigoEst = ?
        ORDER BY UnidadeOrg ASC
    """, [codigo]).fetchall()
    return render_template('estabelecimento_detalhe.html', est=est, unidades=unidades)


# --- MUNICIPIO ---
@APP.route('/municipios')
def listar_municipios():
    data = db.execute("""
        SELECT M.*, D.Distrito
        FROM MUNICIPIO M
        LEFT JOIN DISTRITO D ON M.CodigoDistrito = D.CodigoDistrito
        ORDER BY M.Municipio ASC
    """).fetchall()
    return render_template('municipios.html', data=data)

@APP.route('/municipios/<codigo>')
def detalhe_municipio(codigo):
    municipio = db.execute("""
        SELECT M.*, D.Distrito
        FROM MUNICIPIO M
        LEFT JOIN DISTRITO D ON M.CodigoDistrito = D.CodigoDistrito
        WHERE M.CodigoMunicipio = ?
    """, [codigo]).fetchone()
    if municipio is None:
        abort(404)
    unidades = db.execute("""
        SELECT CodigoUO, UnidadeOrg
        FROM UNIDADE_ORG
        WHERE CodigoMunicipio = ?
        ORDER BY UnidadeOrg ASC
    """, [codigo]).fetchall()
    return render_template('municipio_detalhe.html', municipio=municipio, unidades=unidades)


# --- DISTRITO ---
@APP.route('/distritos')
def listar_distritos():
    data = db.execute("""
        SELECT *
        FROM DISTRITO
        ORDER BY Distrito ASC
    """).fetchall()
    return render_template('distritos.html', data=data)

@APP.route('/distritos/<codigo>')
def detalhe_distrito(codigo):
    distrito = db.execute("""
        SELECT *
        FROM DISTRITO
        WHERE CodigoDistrito = ?
    """, [codigo]).fetchone()
    if distrito is None:
        abort(404)
    municipios = db.execute("""
        SELECT CodigoMunicipio, Municipio
        FROM MUNICIPIO
        WHERE CodigoDistrito = ?
        ORDER BY Municipio ASC
    """, [codigo]).fetchall()
    return render_template('distrito_detalhe.html', distrito=distrito, municipios=municipios)


# --- AREA_DETALHADA ---
@APP.route('/areas_detalhadas')
def listar_areas_detalhadas():
    data = db.execute("""
        SELECT AD.*, AE.AreaEspecifica
        FROM AREA_DETALHADA AD
        LEFT JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        ORDER BY AD.AreaDetalhada ASC
    """).fetchall()
    return render_template('areas_detalhadas.html', data=data)

@APP.route('/areas_detalhadas/<codigo>')
def detalhe_area_detalhada(codigo):
    area = db.execute("""
        SELECT AD.*, AE.AreaEspecifica
        FROM AREA_DETALHADA AD
        LEFT JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        WHERE AD.CodigoAreaDetalhada = ?
    """, [codigo]).fetchone()
    if area is None:
        abort(404)
    cursos = db.execute("""
        SELECT CodigoCurso, Curso, Ciclo
        FROM CURSO
        WHERE CodigoAreaDetalhada = ?
        ORDER BY Curso ASC
    """, [codigo]).fetchall()
    return render_template('area_detalhada_detalhe.html', area=area, cursos=cursos)


# --- AREA_ESPECIFICA ---
@APP.route('/areas_especificas')
def listar_areas_especificas():
    data = db.execute("""
        SELECT AE.*, AF.Area
        FROM AREA_ESPECIFICA AE
        LEFT JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        ORDER BY AE.AreaEspecifica ASC
    """).fetchall()
    return render_template('areas_especificas.html', data=data)

@APP.route('/areas_especificas/<codigo>')
def detalhe_area_especifica(codigo):
    area = db.execute("""
        SELECT AE.*, AF.Area
        FROM AREA_ESPECIFICA AE
        LEFT JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        WHERE AE.CodigoAreaEspecifica = ?
    """, [codigo]).fetchone()
    if area is None:
        abort(404)
    areas_detalhadas = db.execute("""
        SELECT CodigoAreaDetalhada, AreaDetalhada
        FROM AREA_DETALHADA
        WHERE CodigoAreaEspecifica = ?
        ORDER BY AreaDetalhada ASC
    """, [codigo]).fetchall()
    return render_template('area_especifica_detalhe.html', area=area, areas_detalhadas=areas_detalhadas)


# --- AREA_FORMACAO ---
@APP.route('/areas_formacao')
def listar_areas_formacao():
    data = db.execute("""
        SELECT *
        FROM AREA_FORMACAO
        ORDER BY Area ASC
    """).fetchall()
    return render_template('areas_formacao.html', data=data)

@APP.route('/areas_formacao/<codigo>')
def detalhe_area_formacao(codigo):
    area = db.execute("""
        SELECT *
        FROM AREA_FORMACAO
        WHERE CodigoArea = ?
    """, [codigo]).fetchone()
    if area is None:
        abort(404)
    areas_especificas = db.execute("""
        SELECT CodigoAreaEspecifica, AreaEspecifica
        FROM AREA_ESPECIFICA
        WHERE CodigoArea = ?
        ORDER BY AreaEspecifica ASC
    """, [codigo]).fetchall()
    return render_template('area_formacao_detalhe.html', area=area, areas_especificas=areas_especificas)


# ==============================================================================
# 3. ENDPOINTS DAS 10 INTERROGAÇÕES (/1 a /10)
# ==============================================================================

@APP.route('/1')
def pergunta1():
    data = db.execute('''
        SELECT CodigoCurso, Curso, Ciclo
        FROM CURSO
        ORDER BY Curso ASC
    ''').fetchall()
    return render_template('template1.html', data=data)

@APP.route('/2')
def pergunta2():
    data = db.execute('''
        SELECT CodigoCurso, Curso, Ciclo, Total
        FROM CURSO
        WHERE Total > 500
        ORDER BY Total DESC
    ''').fetchall()
    return render_template('template2.html', data=data)

@APP.route('/3')
def pergunta3():
    data = db.execute('''
        SELECT CodigoCurso, Curso, Mulheres, Total
        FROM CURSO
        WHERE Mulheres > (Total * 0.7)
        ORDER BY CodigoCurso DESC
    ''').fetchall()
    return render_template('template3.html', data=data)

@APP.route('/4')
def pergunta4():
    data = db.execute('''
        SELECT C.CodigoCurso, C.Curso, E.CodigoEst, E.Estabelecimento, M.CodigoMunicipio, M.Municipio
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        WHERE E.Regime = 'Público'
          AND C.Curso LIKE 'Matemática%'
        ORDER BY E.Estabelecimento ASC, M.Municipio ASC
    ''').fetchall()
    return render_template('template4.html', data=data)

@APP.route('/5')
def pergunta5():
    data = db.execute('''
        SELECT C.CodigoCurso, C.Curso, E.CodigoEst, E.Estabelecimento, M.CodigoMunicipio, M.Municipio, D.CodigoDistrito, D.Distrito, C.Estrangeiro
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        JOIN DISTRITO D ON M.CodigoDistrito = D.CodigoDistrito
        WHERE C.Estrangeiro > 200
        ORDER BY C.Estrangeiro DESC
    ''').fetchall()
    return render_template('template5.html', data=data)

@APP.route('/6')
def pergunta6():
    data = db.execute('''
        SELECT DISTINCT C.CodigoCurso, C.Curso
        FROM CURSO C
        JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        WHERE AF.Area = 'Artes e humanidades'
          AND C.Ano = '2019/2020'
        ORDER BY C.Curso ASC
    ''').fetchall()
    return render_template('template6.html', data=data)

@APP.route('/7')
def pergunta7():
    data = db.execute('''
        SELECT C.CodigoCurso, C.Curso, E.CodigoEst, E.Estabelecimento, M.CodigoMunicipio, M.Municipio, C.Bolseiro, C.Total
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        WHERE AF.Area LIKE 'Engenharia%'
          AND C.Bolseiro > (C.Total * 0.2)
        ORDER BY C.Bolseiro DESC
    ''').fetchall()
    return render_template('template7.html', data=data)

@APP.route('/8')
def pergunta8():
    data = db.execute('''
        SELECT E.CodigoEst, E.Estabelecimento, 
               COUNT(C.CodigoCurso) AS TotalCursos, 
               SUM(C.Total) AS TotalAlunos
        FROM ESTABELECIMENTO E
        JOIN UNIDADE_ORG U ON E.CodigoEst = U.CodigoEst
        JOIN CURSO C ON U.CodigoUO = C.CodigoUO
        GROUP BY E.CodigoEst, E.Estabelecimento
        ORDER BY TotalAlunos DESC
    ''').fetchall()
    return render_template('template8.html', data=data)

@APP.route('/9')
def pergunta9():
    data = db.execute('''
        SELECT C.CodigoCurso, C.Curso, E.CodigoEst, E.Estabelecimento, AF.CodigoArea, AF.Area
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN AREA_DETALHADA AD ON C.CodigoAreaDetalhada = AD.CodigoAreaDetalhada
        JOIN AREA_ESPECIFICA AE ON AD.CodigoAreaEspecifica = AE.CodigoAreaEspecifica
        JOIN AREA_FORMACAO AF ON AE.CodigoArea = AF.CodigoArea
        WHERE AF.CodigoArea NOT IN (
            SELECT AE2.CodigoArea
            FROM CURSO C2
            JOIN AREA_DETALHADA AD2 ON C2.CodigoAreaDetalhada = AD2.CodigoAreaDetalhada
            JOIN AREA_ESPECIFICA AE2 ON AD2.CodigoAreaEspecifica = AE2.CodigoAreaEspecifica
            WHERE C2.Estrangeiro >= 100
        )
        ORDER BY C.Curso ASC
    ''').fetchall()
    return render_template('template9.html', data=data)

@APP.route('/10')
def pergunta10():
    data = db.execute('''
        SELECT M.CodigoMunicipio, M.Municipio, 
               E.CodigoEst, E.Estabelecimento, 
               C.CodigoCurso, C.Curso,
               ROUND((C.Estrangeiro * 100.0) / C.Total, 2) AS PercentagemEstrangeiros
        FROM CURSO C
        JOIN UNIDADE_ORG U ON C.CodigoUO = U.CodigoUO
        JOIN ESTABELECIMENTO E ON U.CodigoEst = E.CodigoEst
        JOIN MUNICIPIO M ON U.CodigoMunicipio = M.CodigoMunicipio
        WHERE C.Total > 100
        ORDER BY PercentagemEstrangeiros DESC
    ''').fetchall()
    return render_template('template10.html', data=data)

if __name__ == '__main__':
    APP.run(debug=True)
