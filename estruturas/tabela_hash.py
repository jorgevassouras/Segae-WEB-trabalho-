class NoHash:
    def __init__(self, chave, valor):
        self.chave = chave
        self.valor = valor
        self.proximo = None


class TabelaHash:
    def __init__(self, capacidade=101):  # Número primo reduz colisões
        self.capacidade = capacidade
        self.tabela = [None] * capacidade
        self.tamanho = 0

    def _funcao_hash(self, chave):
        # Converte a chave (int ou str) para um índice válido no array
        if isinstance(chave, int):
            return chave % self.capacidade
        soma = 0
        for char in str(chave):
            soma = (soma * 31 + ord(char)) % self.capacidade
        return soma

    def inserir(self, chave, valor):
        indice = self._funcao_hash(chave)
        atual = self.tabela[indice]

        # Se a chave já existe, atualiza o valor (evita duplicação)
        while atual is not None:
            if atual.chave == chave:
                atual.valor = valor
                return
            atual = atual.proximo

        # Insere no início da lista encadeada daquele balde (O(1))
        novo_no = NoHash(chave, valor)
        novo_no.proximo = self.tabela[indice]
        self.tabela[indice] = novo_no
        self.tamanho += 1

    def buscar(self, chave):
        indice = self._funcao_hash(chave)
        atual = self.tabela[indice]
        while atual is not None:
            if atual.chave == chave:
                return atual.valor
            atual = atual.proximo
        return None

    def remover(self, chave):
        indice = self._funcao_hash(chave)
        atual = self.tabela[indice]
        anterior = None

        while atual is not None:
            if atual.chave == chave:
                if anterior is None:
                    self.tabela[indice] = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                self.tamanho -= 1
                return True
            anterior = atual
            atual = atual.proximo
        return False

    def listar_todos(self):
        # Retorna uma lista simples apenas para exibição na interface
        elementos = []
        for balde in self.tabela:
            atual = balde
            while atual is not None:
                elementos.append(atual.valor)
                atual = atual.proximo
        return elementos
