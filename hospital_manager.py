from datetime import datetime
from estruturas.lista_ligada import ListaDuplamenteLigada
from estruturas.min_heap import MinHeapIndexado
from estruturas.tabela_hash import TabelaHash
from models import NIVEIS_RISCO, Medico, Paciente


def comparar_pacientes(a, b):
    # 1. Menor risco (1 vence 2)
    if a.risco != b.risco:
        return a.risco < b.risco
    # 2. Menor horário/ordem de chegada
    if a.ordem_chegada != b.ordem_chegada:
        return a.ordem_chegada < b.ordem_chegada
    # 3. Menor ID
    return a.id < b.id


def comparar_medicos(a, b):
    # 1. Menor número de consultas concluídas
    if a.consultas_concluidas != b.consultas_concluidas:
        return a.consultas_concluidas < b.consultas_concluidas
    # 2. Há mais tempo sem receber paciente (menor timestamp/ordem de atribuição)
    if a.ultima_atribuicao != b.ultima_atribuicao:
        return a.ultima_atribuicao < b.ultima_atribuicao
    # 3. Menor ID
    return a.id < b.id


class HospitalManager:
    def __init__(self):
        # Estruturas principais
        self.pacientes_hash = TabelaHash(capacidade=101)
        self.medicos_hash = TabelaHash(capacidade=53)
        self.historico_chegada = ListaDuplamenteLigada()
        self.fila_prioridade = MinHeapIndexado(comparar_pacientes)
        self.medicos_disponiveis = MinHeapIndexado(comparar_medicos)

        # Geradores sequenciais
        self._seq_paciente = 1
        self._seq_medico = 1
        self._relogio_logico = 1  # Garante precisão de milissegundos nos empates

    # --- PACIENTES ---
    def cadastrar_paciente(self, nome, risco):
        if not nome or not nome.strip():
            raise ValueError("Informe o nome do paciente.")
        if risco not in NIVEIS_RISCO:
            raise ValueError("Nível de risco inválido (deve ser 1 a 5).")

        p = Paciente(self._seq_paciente, nome.strip(), risco, self._relogio_logico)
        self._seq_paciente += 1
        self._relogio_logico += 1

        self.pacientes_hash.inserir(p.id, p)
        p.no_lista = self.historico_chegada.inserir_fim(p)
        self.fila_prioridade.inserir(p)
        return p

    def reclassificar_paciente(self, id_paciente, novo_risco):
        p = self.pacientes_hash.buscar(int(id_paciente))
        if not p:
            raise ValueError("Paciente não encontrado.")
        if p.situacao != "Aguardando":
            raise ValueError(
                "Apenas pacientes 'Aguardando' podem ser reclassificados."
            )
        if novo_risco not in NIVEIS_RISCO:
            raise ValueError("Risco inválido.")

        p.risco = int(novo_risco)
        self.fila_prioridade.atualizar_prioridade(p)
        return p

    def cancelar_paciente(self, id_paciente):
        p = self.pacientes_hash.buscar(int(id_paciente))
        if not p:
            raise ValueError("Paciente não encontrado.")
        if p.situacao in ["Concluído", "Cancelado"]:
            raise ValueError("Atendimento já finalizado.")

        if p.situacao == "Aguardando":
            self.fila_prioridade.remover_item(p)
        elif p.situacao == "Em atendimento":
            # Libera o médico sem incrementar contador!
            m = self.medicos_hash.buscar(p.medico_id)
            if m:
                m.paciente_atual_id = None
                m.situacao = "Disponível"
                self.medicos_disponiveis.inserir(m)

        p.situacao = "Cancelado"
        p.medico_id = None
        return p

    # --- MÉDICOS ---
    def cadastrar_medico(self, nome, crm):
        if not nome or not nome.strip() or not crm or not crm.strip():
            raise ValueError("Informe nome e CRM do médico.")
        m = Medico(self._seq_medico, nome.strip(), crm.strip(), self._relogio_logico)
        self._seq_medico += 1
        self._relogio_logico += 1

        self.medicos_hash.inserir(m.id, m)
        self.medicos_disponiveis.inserir(m)
        return m

    def alterar_disponibilidade_medico(self, id_medico, nova_situacao):
        m = self.medicos_hash.buscar(int(id_medico))
        if not m:
            raise ValueError("Médico não encontrado.")
        if m.situacao == "Em atendimento":
            raise ValueError(
                "Não é possível alterar disponibilidade durante um atendimento."
            )
        if nova_situacao not in ["Disponível", "Indisponível"]:
            raise ValueError("Situação inválida.")

        if m.situacao == nova_situacao:
            return m

        if nova_situacao == "Indisponível":
            self.medicos_disponiveis.remover_item(m)
            m.situacao = "Indisponível"
        else:
            m.situacao = "Disponível"
            self.medicos_disponiveis.inserir(m)
        return m

    # --- CHAMADA E ATENDIMENTOS ---
    def chamar_proximo(self):
        if len(self.fila_prioridade) == 0:
            raise ValueError("Não há pacientes aguardando na fila.")
        if len(self.medicos_disponiveis) == 0:
            # Regra: se não houver médico, não remove paciente da espera!
            raise ValueError(
                "Nenhum médico disponível no momento. Paciente mantido na fila."
            )

        paciente = self.fila_prioridade.extrair_minimo()
        medico = self.medicos_disponiveis.extrair_minimo()

        paciente.situacao = "Em atendimento"
        paciente.medico_id = medico.id
        paciente.horario_inicio_atendimento = datetime.now().strftime("%H:%M:%S")

        medico.situacao = "Em atendimento"
        medico.paciente_atual_id = paciente.id
        medico.ultima_atribuicao = self._relogio_logico
        self._relogio_logico += 1

        return paciente, medico

    def concluir_atendimento(self, id_paciente):
        p = self.pacientes_hash.buscar(int(id_paciente))
        if not p or p.situacao != "Em atendimento":
            raise ValueError("Paciente não está em atendimento.")

        m = self.medicos_hash.buscar(p.medico_id)
        p.situacao = "Concluído"

        if m:
            m.consultas_concluidas += 1  # Incrementa SOMENTE na conclusão
            m.paciente_atual_id = None
            m.situacao = "Disponível"
            self.medicos_disponiveis.inserir(m)

    def desfazer_chamada(self, id_paciente):
        p = self.pacientes_hash.buscar(int(id_paciente))
        if not p or p.situacao != "Em atendimento":
            raise ValueError("Paciente não está em atendimento.")

        m = self.medicos_hash.buscar(p.medico_id)

        # Devolve paciente para a fila de prioridade (mantendo ordem de chegada original!)
        p.situacao = "Aguardando"
        p.medico_id = None
        p.horario_inicio_atendimento = None
        self.fila_prioridade.inserir(p)

        # Devolve médico para disponíveis sem incrementar consultas
        if m:
            m.paciente_atual_id = None
            m.situacao = "Disponível"
            self.medicos_disponiveis.inserir(m)

    # --- CENÁRIO DE TESTES DA SEÇÃO 7 ---
    def popular_dados_teste(self):
        # 3 médicos empatados com 0 consultas (para testar desempate por tempo ocioso e ID)
        self.cadastrar_medico("Dra. Ana Silva", "CRM-RJ 1010")
        self.cadastrar_medico("Dr. Bruno Costa", "CRM-RJ 2020")
        self.cadastrar_medico("Dra. Carla Dias", "CRM-RJ 3030")

        # Pacientes fora de ordem de urgência e com empates
        self.cadastrar_paciente("João (Pouco urgente)", 4)
        self.cadastrar_paciente("Maria (Urgente 1)", 3)
        self.cadastrar_paciente("Pedro (Emergência)", 1)
        self.cadastrar_paciente("Lucas (Urgente 2 - empate)", 3)
        self.cadastrar_paciente("Fernanda (Muito urgente)", 2)
