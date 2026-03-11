from flask import Flask, render_template, request, redirect
import oracledb
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

DB_USER = os.environ.get("DB_USER")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
DB_DSN = os.environ.get("DB_DSN")


def get_connection():
    return oracledb.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=DB_DSN
    )


@app.route("/")
def index():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id_ativo, nome, setor, preco_base, estoque
        FROM TB_ATIVOS_GALACTICOS
        ORDER BY id_ativo
    """)

    ativos = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("index.html", ativos=ativos)


@app.route("/processar", methods=["POST"])
def processar():

    evento = request.form["evento"]
    setor = request.form["setor"]

    conn = get_connection()
    cursor = conn.cursor()

    plsql = """
    DECLARE
        v_evento VARCHAR2(50) := :evento;
        v_setor VARCHAR2(20) := :setor;
        v_percentual NUMBER;

        CURSOR c_ativos IS
            SELECT id_ativo, preco_base
            FROM TB_ATIVOS_GALACTICOS
            WHERE setor = v_setor;

        v_novo_preco NUMBER;

    BEGIN

        IF v_evento = 'RADIACAO' THEN
            v_percentual := 0.20;

        ELSIF v_evento = 'DESCOBERTA_MINA' THEN
            v_percentual := -0.15;

        ELSIF v_evento = 'CRISE_ENERGIA' THEN
            v_percentual := 0.30;

        ELSIF v_evento = 'EXPLOSAO_DADOS' THEN
            v_percentual := 0.25;

        ELSIF v_evento = 'SABOTAGEM' THEN
            v_percentual := -0.10;

        END IF;

        FOR r IN c_ativos LOOP

            v_novo_preco := r.preco_base + (r.preco_base * v_percentual);

            UPDATE TB_ATIVOS_GALACTICOS
            SET preco_base = v_novo_preco
            WHERE id_ativo = r.id_ativo;

        END LOOP;

    END;
    """

    cursor.execute(plsql, {"evento": evento, "setor": setor})

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run()