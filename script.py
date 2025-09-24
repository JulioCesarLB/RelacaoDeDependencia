import pandas as pd
import networkx as nx
import numpy as np

# Simulação: leitura da sua base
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

# Converter para formato longo (apenas dependências > 0)
df_long = df_dependencia.stack().reset_index()
df_long.columns = ["De", "Para", "Dependencia"]
df_long = df_long[df_long["Dependencia"] > 0]

# Salvar em CSV compacto
df_long.to_csv("dependencias_sparse.csv", index=False, encoding="utf-8")

print("Dependências salvas em formato longo (apenas valores > 0).")
print(df_long.head())
