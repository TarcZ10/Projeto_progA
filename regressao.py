import statsmodels.api as sm

from analise_dados import (
    carregar_dataframes,
    saldo_mensal_conta
)

def classificar_tendencia(coeficiente_angular):

    tolerancia = 0.01

    if coeficiente_angular > tolerancia:
        return "Crescente"

    elif coeficiente_angular < -tolerancia:
        return "Decrescente"

    else:
        return "Estável"


def calcular_regressao(df_transacoes, numero_conta):

    dados = saldo_mensal_conta(
        df_transacoes, numero_conta
    ).copy()

    if len(dados) < 3:
        return None

    dados["tempo"] = range(len(dados))

    X = dados["tempo"]
    y = dados["saldo"]

    X = sm.add_constant(X)

    modelo = sm.OLS(y, X)

    resultado = modelo.fit()

    intercepto = resultado.params["const"]

    coeficiente_angular = resultado.params["tempo"]

    if dados["saldo"].nunique() == 1:
        r2 = None
    else:
        r2 = resultado.rsquared

    tendencia = classificar_tendencia(
        coeficiente_angular
    )

    dados["saldo_estimado"] = resultado.predict(X)

    return {
        "dados": dados,
        "intercepto": intercepto,
        "coeficiente_angular": coeficiente_angular,
        "r2": r2,
        "tendencia": tendencia
    }


if __name__ == "__main__":

    df_clientes, df_contas, df_transacoes = (
        carregar_dataframes()
    )

    analise = calcular_regressao(df_transacoes, 1)

    if analise is None:

        print("Histórico insuficiente para regressão.")

    else:

        print(analise["dados"].round(2))

        print("\nRESULTADO DA REGRESSÃO")

        print(
            "Intercepto:",
            analise["intercepto"]
        )

        print(
            "Coeficiente angular:",
            analise["coeficiente_angular"]
        )

        print("R²:", analise["r2"])

        print("Tendência:", analise["tendencia"])
