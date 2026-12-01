# SIGAE WEB

Estrutura de Dados Avançados - Univassouras. Aplicação web (Flask) com estruturas implementadas à mão.

## Executar
```
pip install flask
python app.py
```
Abra http://127.0.0.1:5000 e clique em "Popular Cenário de Teste".

## Testes
```
python -m unittest discover -s testes -v
```

## Estruturas
- Tabela Hash (encadeamento): busca de paciente e médico por ID.
- Lista duplamente ligada: histórico por chegada, remoção O(1) por ponteiro.
- Min-Heap indexado: fila de pacientes (risco, chegada, ID) e médicos (consultas, ociosidade, ID); atualização e remoção O(log n).
