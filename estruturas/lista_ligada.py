class NoDuplo:
    def __init__(self, dado):
        self.dado = dado
        self.anterior = None
        self.proximo = None


class ListaDuplamenteLigada:
    def __init__(self):
        self.inicio = None
        self.fim = None
        self.tamanho = 0

    def inserir_fim(self, dado):
        novo_no = NoDuplo(dado)
        if self.fim is None:
            self.inicio = novo_no
            self.fim = novo_no
        else:
            novo_no.anterior = self.fim
            self.fim.proximo = novo_no
            self.fim = novo_no
        self.tamanho += 1
        return novo_no  # Retorna o ponteiro do nó para remoção em O(1) se necessário

    def remover_no(self, no):
        if no is None:
            return
        if no.anterior is not None:
            no.anterior.proximo = no.proximo
        else:
            self.inicio = no.proximo

        if no.proximo is not None:
            no.proximo.anterior = no.anterior
        else:
            self.fim = no.anterior

        no.anterior = None
        no.proximo = None
        self.tamanho -= 1

    def listar_cronologico(self):
        resultado = []
        atual = self.inicio
        while atual is not None:
            resultado.append(atual.dado)
            atual = atual.proximo
        return resultado
