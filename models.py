from datetime import datetime

NIVEIS_RISCO = {
    1: "1 - Emergência",
    2: "2 - Muito urgente",
    3: "3 - Urgente",
    4: "4 - Pouco urgente",
    5: "5 - Não urgente",
}


class Paciente:
    def __init__(self, id_paciente, nome, risco, ordem_chegada):
        self.id = id_paciente
        self.nome = nome
        self.risco = int(risco)  # 1 a 5
        self.ordem_chegada = ordem_chegada  # Contador monotônico para desempate exato
        self.horario_chegada = datetime.now().strftime("%H:%M:%S")
        self.situacao = "Aguardando"  # Aguardando, Em atendimento, Concluído, Cancelado

        # Ponteiros auxiliares para operações em O(1) / O(log n)
        self.indice_heap = -1
        self.no_lista = None
        self.medico_id = None
        self.horario_inicio_atendimento = None


class Medico:
    def __init__(self, id_medico, nome, crm, ordem_cadastro):
        self.id = id_medico
        self.nome = nome
        self.crm = crm
        self.situacao = "Disponível"  # Disponível, Em atendimento, Indisponível
        self.consultas_concluidas = 0
        # Quanto menor este número, há mais tempo está sem atender
        self.ultima_atribuicao = ordem_cadastro

        # Ponteiro auxiliar
        self.indice_heap = -1
        self.paciente_atual_id = None
