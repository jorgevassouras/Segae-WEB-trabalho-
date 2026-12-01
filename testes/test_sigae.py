"""Testes do SIGAE WEB. Execute: python -m unittest discover -s testes -v (na raiz do projeto)"""
import os, sys, time, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hospital_manager import HospitalManager
from estruturas.min_heap import MinHeapIndexado
from estruturas.tabela_hash import TabelaHash


class TestOrdemFila(unittest.TestCase):
    def test_prioridade_e_empate(self):
        s = HospitalManager()
        s.cadastrar_medico("A", "1"); s.cadastrar_medico("B", "2"); s.cadastrar_medico("C", "3")
        for n, r in [("Joao", 4), ("Maria", 3), ("Pedro", 1), ("Lucas", 3), ("Fernanda", 2)]:
            s.cadastrar_paciente(n, r)
        ordem = [p.nome for p in s.fila_prioridade.listar_ordenado_simulacao()]
        self.assertEqual(ordem, ["Pedro", "Fernanda", "Maria", "Lucas", "Joao"])


class TestMedicos(unittest.TestCase):
    def setUp(self):
        self.s = HospitalManager()
        for i in range(3):
            self.s.cadastrar_medico(f"M{i+1}", f"CRM{i+1}")
        for i in range(6):
            self.s.cadastrar_paciente(f"P{i+1}", 3)

    def test_desempate_medicos(self):
        # 3 médicos com 0 consultas: desempate por tempo ocioso (cadastro), depois ID
        ids = []
        for _ in range(3):
            p, m = self.s.chamar_proximo(); ids.append(m.id)
        self.assertEqual(ids, [1, 2, 3])
        # Conclui em ordem inversa: M3 (1 consulta) ... todos com 1; vence quem está há mais tempo sem paciente
        for pid in (3, 1, 2):
            self.s.concluir_atendimento(pid)
        _, m = self.s.chamar_proximo()
        self.assertEqual(m.id, 1)  # todos 1 consulta; M1 recebeu paciente há mais tempo

    def test_menor_carga(self):
        p1, m1 = self.s.chamar_proximo(); self.s.concluir_atendimento(p1.id)   # M1: 1
        p2, m2 = self.s.chamar_proximo(); p3, m3 = self.s.chamar_proximo()
        self.assertEqual((m2.id, m3.id), (2, 3))  # M1 tem 1 consulta, fica por último

    def test_sem_medico_mantem_fila(self):
        for m in (1, 2, 3):
            self.s.alterar_disponibilidade_medico(m, "Indisponível")
        antes = len(self.s.fila_prioridade)
        with self.assertRaises(ValueError):
            self.s.chamar_proximo()
        self.assertEqual(len(self.s.fila_prioridade), antes)

    def test_desfazer_cancelar_nao_contam(self):
        p, m = self.s.chamar_proximo()
        self.s.desfazer_chamada(p.id)
        self.assertEqual(m.consultas_concluidas, 0)
        self.assertEqual(p.situacao, "Aguardando")
        p, m = self.s.chamar_proximo()
        self.s.cancelar_paciente(p.id)
        self.assertEqual(m.consultas_concluidas, 0)
        self.assertEqual(m.situacao, "Disponível")

    def test_medico_ocupado_nao_alterado(self):
        _, m = self.s.chamar_proximo()
        with self.assertRaises(ValueError):
            self.s.alterar_disponibilidade_medico(m.id, "Indisponível")

    def test_desfazer_preserva_ordem_chegada(self):
        p, _ = self.s.chamar_proximo()          # P1
        self.s.desfazer_chamada(p.id)
        p2, _ = self.s.chamar_proximo()
        self.assertEqual(p2.id, p.id)


class TestConsistencia(unittest.TestCase):
    def test_reclassificar_sem_duplicar(self):
        s = HospitalManager(); s.cadastrar_medico("A", "1")
        for i in range(20):
            s.cadastrar_paciente(f"P{i}", 5)
        for i in range(1, 21):
            s.reclassificar_paciente(i, (i % 5) + 1)
        for i in range(1, 21, 3):
            s.cancelar_paciente(i)
        fila = s.fila_prioridade.listar_ordenado_simulacao()
        ids = [p.id for p in fila]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(p.situacao == "Aguardando" for p in fila))
        riscos = [(p.risco, p.ordem_chegada) for p in fila]
        self.assertEqual(riscos, sorted(riscos))
        self.assertEqual(len(fila), sum(1 for p in s.historico_chegada.listar_cronologico() if p.situacao == "Aguardando"))

    def test_reclassificar_so_aguardando(self):
        s = HospitalManager(); s.cadastrar_medico("A", "1"); s.cadastrar_paciente("X", 3)
        p, _ = s.chamar_proximo()
        with self.assertRaises(ValueError):
            s.reclassificar_paciente(p.id, 1)

    def test_validacoes(self):
        s = HospitalManager()
        with self.assertRaises(ValueError): s.cadastrar_paciente("X", 9)
        with self.assertRaises(ValueError): s.cadastrar_paciente("  ", 1)


class TestCasoAdverso(unittest.TestCase):
    def test_heap_entradas_ordenadas_e_muitas_atualizacoes(self):
        h = MinHeapIndexado(lambda a, b: a.v < b.v)
        class It:
            def __init__(self, v): self.v = v; self.indice_heap = -1
        itens = [It(i) for i in range(5000)]   # entrada já ordenada
        t = time.perf_counter()
        for x in itens: h.inserir(x)
        for x in itens[::2]:
            x.v = -x.v; h.atualizar_prioridade(x)
        out = []
        while len(h): out.append(h.extrair_minimo().v)
        self.assertEqual(out, sorted(out))
        print(f"\n[adverso] heap 5000 itens ordenados + 2500 atualizacoes: {time.perf_counter()-t:.3f}s")

    def test_hash_colisoes(self):
        th = TabelaHash(capacidade=101)
        chaves = [i * 101 for i in range(1, 2001)]   # todas no mesmo balde
        t = time.perf_counter()
        for k in chaves: th.inserir(k, k)
        self.assertTrue(all(th.buscar(k) == k for k in chaves))
        self.assertEqual(th.tamanho, 2000)
        th.inserir(101, "novo"); self.assertEqual(th.tamanho, 2000)  # sem duplicar
        for k in chaves: self.assertTrue(th.remover(k))
        self.assertEqual(th.tamanho, 0)
        print(f"\n[adverso] hash 2000 colisoes no mesmo balde (degenera para O(n)): {time.perf_counter()-t:.3f}s")


if __name__ == "__main__":
    unittest.main(verbosity=2)
