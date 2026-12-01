class MinHeapIndexado:
    def __init__(self, funcao_comparacao, attr_indice="indice_heap"):
        """
        funcao_comparacao(a, b): deve retornar True se 'a' tem maior prioridade que 'b'.
        attr_indice: nome do atributo no objeto onde o índice atual no heap será salvo.
        """
        self.dados = []
        self.comparar = funcao_comparacao
        self.attr_indice = attr_indice

    def __len__(self):
        return len(self.dados)

    def _set_indice(self, item, idx):
        setattr(item, self.attr_indice, idx)

    def _get_indice(self, item):
        return getattr(item, self.attr_indice, -1)

    def _trocar(self, i, j):
        self.dados[i], self.dados[j] = self.dados[j], self.dados[i]
        self._set_indice(self.dados[i], i)
        self._set_indice(self.dados[j], j)

    def _subir(self, idx):
        while idx > 0:
            pai = (idx - 1) // 2
            if self.comparar(self.dados[idx], self.dados[pai]):
                self._trocar(idx, pai)
                idx = pai
            else:
                break

    def _descer(self, idx):
        n = len(self.dados)
        while True:
            menor = idx
            esq = 2 * idx + 1
            dir = 2 * idx + 2

            if esq < n and self.comparar(self.dados[esq], self.dados[menor]):
                menor = esq
            if dir < n and self.comparar(self.dados[dir], self.dados[menor]):
                menor = dir

            if menor != idx:
                self._trocar(idx, menor)
                idx = menor
            else:
                break

    def inserir(self, item):
        self.dados.append(item)
        idx = len(self.dados) - 1
        self._set_indice(item, idx)
        self._subir(idx)

    def extrair_minimo(self):
        if not self.dados:
            return None
        raiz = self.dados[0]
        ultimo = self.dados.pop()
        self._set_indice(raiz, -1)

        if self.dados:
            self.dados[0] = ultimo
            self._set_indice(ultimo, 0)
            self._descer(0)
        return raiz

    def remover_item(self, item):
        idx = self._get_indice(item)
        if idx < 0 or idx >= len(self.dados):
            return False

        ultimo = self.dados.pop()
        self._set_indice(item, -1)

        if idx < len(self.dados):
            self.dados[idx] = ultimo
            self._set_indice(ultimo, idx)
            self._subir(idx)
            self._descer(idx)
        return True

    def atualizar_prioridade(self, item):
        idx = self._get_indice(item)
        if 0 <= idx < len(self.dados):
            self._subir(idx)
            self._descer(idx)

    def listar_ordenado_simulacao(self):
        # Apenas para exibição na tela sem destruir o heap original
        copia = MinHeapIndexado(self.comparar, attr_indice="_temp_idx")
        for item in self.dados:
            copia.inserir(item)
        ordenados = []
        while len(copia) > 0:
            ordenados.append(copia.extrair_minimo())
        return ordenados
