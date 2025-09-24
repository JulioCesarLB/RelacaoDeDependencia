import pandas as pd
import networkx as nx
import numpy as np

# ==============================
# Input: CNPJ de interesse
# ==============================
cnpj_alvo = input("Digite o CNPJ de interesse (ex: CNPJ_07089): ").strip()

# Ler base de dados
df = pd.read_excel("Challenge FIAP - Bases.xlsx", sheet_name="Base 2 - Transações")

# Criar grafo direcionado
G = nx.DiGraph()

for _, row in df.iterrows():
    pagador = row["ID_PGTO"]
    recebedor = row["ID_RCBE"]
    valor = row["VL"]
    # Adiciona aresta acumulando valores se já existir
    if G.has_edge(pagador, recebedor):
        G[pagador][recebedor]["weight"] += valor
    else:
        G.add_edge(pagador, recebedor, weight=valor)

# Normalizar os pesos por pagador (soma = 1)
for node in G.nodes():
    total = sum(G[node][nbr]["weight"] for nbr in G.successors(node))
    if total > 0:
        for nbr in G.successors(node):
            G[node][nbr]["weight"] /= total

# Criar matriz de adjacência normalizada
nodes = list(G.nodes())
n = len(nodes)
M = np.zeros((n, n))
node_index = {node: i for i, node in enumerate(nodes)}

for u, v, data in G.edges(data=True):
    M[node_index[u], node_index[v]] = data["weight"]

# Dependência total = (I - M)^(-1) - I
I = np.eye(n)
dependencia_total = np.linalg.inv(I - M) - I

# Transformar em DataFrame
df_dependencia = pd.DataFrame(dependencia_total, index=nodes, columns=nodes)

# ==============================
# Filtrar apenas dependências relacionadas ao CNPJ alvo
# ==============================
if cnpj_alvo not in df_dependencia.index:
    raise ValueError(f"O CNPJ {cnpj_alvo} não foi encontrado na base.")

# Pegar todas as dependências do CNPJ alvo (quem ele depende e quem depende dele)
df_cnpj = df_dependencia.loc[cnpj_alvo, :]
df_cnpj = df_cnpj[df_cnpj > 0].reset_index()
df_cnpj.columns = ["CNPJ_Destino", "Dependencia"]

# Salvar resultado
output_file = f"dependencias_{cnpj_alvo}.csv"
df_cnpj.to_csv(output_file, index=False, encoding="utf-8")

print(f"Dependências do {cnpj_alvo} salvas em: {output_file}")
print(df_cnpj.head())
