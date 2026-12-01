from conta import Conta
from transacao import Transacao

class ContaPoupanca(Conta):
    def __init__(self, numero, cliente):
        super().__init__(numero, cliente)
        self.__taxa_rendimento = 0.005

    @property
    def tipo(self):
        return "Poupança"


    def aplicar_rendimento(self, data):
        rendimento = round(
            self._saldo * self.__taxa_rendimento, 2
        )

        transacao = Transacao(
            "Rendimento",
            rendimento,
            data
        )

        self._saldo += rendimento

        self._historico_transacoes.append(transacao)

        return True, self._saldo
