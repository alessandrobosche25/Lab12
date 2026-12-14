import networkx as nx
from database.dao import DAO

FATTORE_STRADA = {"autostrada": 1, "statale": 1.5, "sterrata": 2}

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self._magazzini = DAO.get_magazzini()
        self._id_map = {magazzino.id: magazzino for magazzino in self._magazzini}

        self._cammino_ottimo = []
        self._costo_ottimo = -1
        self._grafo_soglia = None

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()
        rotte = DAO.get_rotte_fino_anno(year)
        for rotta in rotte:
            magazzino1 = self._id_map[rotta["id_magazzino1"]]
            magazzino2 = self._id_map[rotta["id_magazzino2"]]
            peso = rotta["distanza"] * FATTORE_STRADA[rotta["tipo_strada"]]
            self.G.add_edge(magazzino1, magazzino2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None
        pesi = [dati["weight"] for u, v, dati in self.G.edges(data=True)]
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for u, v, dati in self.G.edges(data=True):
            if dati["weight"] < soglia:
                minori += 1
            elif dati["weight"] > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def get_cammino_minimo(self, soglia):
        cammino_nx, costo_nx = self.cammino_minimo_networkx(soglia)
        cammino_ric, costo_ric = self.cammino_minimo_ricorsivo(soglia)

        print(f"NetworkX: costo {costo_nx:.2f} {cammino_nx}")
        print(f"Ricorsivo: costo {costo_ric:.2f} {cammino_ric}")
        print(f"Stesso costo: {abs(costo_nx - costo_ric) < 1e-9}")

        return cammino_ric

    def _crea_grafo_soglia(self, soglia):
        grafo_soglia = nx.Graph()
        for u, v, dati in self.G.edges(data=True):
            if dati["weight"] > soglia:
                grafo_soglia.add_edge(u, v, weight=dati["weight"])
        return grafo_soglia

    def _costo_cammino(self, cammino):
        return sum(self.G[cammino[i]][cammino[i + 1]]["weight"] for i in range(len(cammino) - 1))

    def cammino_minimo_networkx(self, soglia):
        grafo_soglia = self._crea_grafo_soglia(soglia)
        miglior_cammino = []
        miglior_costo = -1

        nodi = list(grafo_soglia.nodes())
        for i in range(len(nodi)):
            for j in range(i + 1, len(nodi)):
                partenza = nodi[i]
                arrivo = nodi[j]
                if not nx.has_path(grafo_soglia, partenza, arrivo):
                    continue
                for cammino in nx.shortest_simple_paths(grafo_soglia, partenza, arrivo, weight="weight"):
                    if len(cammino) >= 3:
                        costo = self._costo_cammino(cammino)
                        if miglior_costo == -1 or costo < miglior_costo:
                            miglior_costo = costo
                            miglior_cammino = cammino
                        break

        return miglior_cammino, miglior_costo

    def cammino_minimo_ricorsivo(self, soglia):
        self._grafo_soglia = self._crea_grafo_soglia(soglia)
        self._cammino_ottimo = []
        self._costo_ottimo = -1

        for partenza in self._grafo_soglia.nodes():
            self._ricorsione([partenza], 0)

        return self._cammino_ottimo, self._costo_ottimo

    def _ricorsione(self, cammino_parziale, costo_parziale):
        if len(cammino_parziale) >= 3:
            if self._costo_ottimo == -1 or costo_parziale < self._costo_ottimo:
                self._costo_ottimo = costo_parziale
                self._cammino_ottimo = cammino_parziale.copy()

        ultimo = cammino_parziale[-1]
        for vicino in self._grafo_soglia.neighbors(ultimo):
            if vicino not in cammino_parziale:
                nuovo_costo = costo_parziale + self._grafo_soglia[ultimo][vicino]["weight"]
                if self._costo_ottimo == -1 or nuovo_costo < self._costo_ottimo:
                    cammino_parziale.append(vicino)
                    self._ricorsione(cammino_parziale, nuovo_costo)
                    cammino_parziale.pop()

    def get_peso_arco(self, u, v):
        return self.G[u][v]["weight"]
