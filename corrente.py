from conta import Conta
from transacao import Transacao


class ContaCorrente(Conta):
    def __init__(self, numero, cliente):
        super().__init__(numero, cliente)
        self.__taxa_manutencao = 10.0

    @property
    def tipo(self):
        return "Corrente"



    def descontar_taxa(self, data):
        if self._saldo < self.__taxa_manutencao:
            return False, self._saldo

        transacao = Transacao(
            "Taxa de manutenção",
            self.__taxa_manutencao,
            data
        )

        self._saldo -= self.__taxa_manutencao

        self._historico_transacoes.append(transacao)

        return True, self._saldo

