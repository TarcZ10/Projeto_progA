from datetime import datetime

class Transacao:
    def __init__(self, tipo, valor, data, conta_relacionada=None):
        if not isinstance(data, datetime):
            raise TypeError("A data tem que ser do tipo Datetime!")
        
        self._tipo = tipo
        self._valor = float(valor)
        self._conta_relacionada = conta_relacionada
        self._data = data

    @property
    def tipo(self):
        return self._tipo

    @property
    def valor(self):
        return self._valor

    @property
    def conta_relacionada(self):
        return self._conta_relacionada

    @property
    def data(self):
        return self._data


    def __str__(self):
        data_formatada = self._data.strftime("%d/%m/%Y")

        if self._tipo == "Transferência enviada":
            return (
                f"{data_formatada} - Transferência enviada: "
                f"R$ {self._valor:.2f} "
                f"para conta {self._conta_relacionada}"
            )

        elif self._tipo == "Transferência recebida":
            return (
                f"{data_formatada} - Transferência recebida: "
                f"R$ {self._valor:.2f} "
                f"da conta {self._conta_relacionada}"
            )

        return (
            f"{data_formatada} - {self._tipo}: "
            f"R$ {self._valor:.2f}"
        )
