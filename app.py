from flask import Flask, flash, redirect, render_template, request, url_for
from hospital_manager import HospitalManager
from models import NIVEIS_RISCO

app = Flask(__name__)
app.secret_key = "sigae_chave_academica"

sistema = HospitalManager()


@app.route("/")
def index():
    busca_id = request.args.get("busca_id", "").strip()
    paciente_buscado = None
    if busca_id.isdigit():
        paciente_buscado = sistema.pacientes_hash.buscar(int(busca_id))
        if not paciente_buscado:
            flash(f"Paciente com ID {busca_id} não encontrado.", "erro")

    todos_pacientes = sistema.historico_chegada.listar_cronologico()
    todos_medicos = sistema.medicos_hash.listar_todos()
    todos_medicos.sort(key=lambda m: m.id)  # Apenas para exibição ordenada na tabela

    concluidos = [p for p in todos_pacientes if p.situacao == "Concluído"]

    fila_ordenada = sistema.fila_prioridade.listar_ordenado_simulacao()
    em_atendimento = [p for p in todos_pacientes if p.situacao == "Em atendimento"]

    totais = {
        "Aguardando": sum(1 for p in todos_pacientes if p.situacao == "Aguardando"),
        "Em atendimento": len(em_atendimento),
        "Concluído": sum(1 for p in todos_pacientes if p.situacao == "Concluído"),
        "Cancelado": sum(1 for p in todos_pacientes if p.situacao == "Cancelado"),
        "Medicos_Disp": sum(1 for m in todos_medicos if m.situacao == "Disponível"),
        "Medicos_Ocup": sum(1 for m in todos_medicos if m.situacao != "Disponível"),
    }

    return render_template(
        "index.html",
        totais=totais,
        fila=fila_ordenada,
        em_atendimento=em_atendimento,
        concluidos=concluidos,
        todos_pacientes=todos_pacientes,
        medicos=todos_medicos,
        medicos_dict={m.id: m for m in todos_medicos},  # Só para exibir nome no template
        niveis=NIVEIS_RISCO,
        paciente_buscado=paciente_buscado,
    )


@app.route("/paciente/novo", methods=["POST"])
def novo_paciente():
    try:
        sistema.cadastrar_paciente(request.form["nome"], int(request.form["risco"]))
        flash("Paciente cadastrado com sucesso!", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/paciente/reclassificar/<int:id_p>", methods=["POST"])
def reclassificar(id_p):
    try:
        sistema.reclassificar_paciente(id_p, int(request.form["novo_risco"]))
        flash(f"Risco do paciente #{id_p} atualizado.", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/paciente/cancelar/<int:id_p>", methods=["POST"])
def cancelar(id_p):
    try:
        sistema.cancelar_paciente(id_p)
        flash(f"Atendimento #{id_p} cancelado.", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/medico/novo", methods=["POST"])
def novo_medico():
    try:
        sistema.cadastrar_medico(request.form["nome"], request.form["crm"])
        flash("Médico cadastrado com sucesso!", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/medico/status/<int:id_m>", methods=["POST"])
def status_medico(id_m):
    try:
        sistema.alterar_disponibilidade_medico(id_m, request.form["situacao"])
        flash("Disponibilidade do médico atualizada.", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/chamar", methods=["POST"])
def chamar():
    try:
        p, m = sistema.chamar_proximo()
        flash(f"CHAMADA: Paciente #{p.id} ({p.nome}) -> {m.nome}", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/atendimento/concluir/<int:id_p>", methods=["POST"])
def concluir(id_p):
    try:
        sistema.concluir_atendimento(id_p)
        flash(f"Atendimento #{id_p} concluído!", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/atendimento/desfazer/<int:id_p>", methods=["POST"])
def desfazer(id_p):
    try:
        sistema.desfazer_chamada(id_p)
        flash(f"Chamada #{id_p} desfeita. Paciente retornou à fila.", "sucesso")
    except Exception as e:
        flash(str(e), "erro")
    return redirect(url_for("index"))


@app.route("/popular", methods=["POST"])
def popular():
    sistema.popular_dados_teste()
    flash("Cenário de testes carregado!", "sucesso")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
