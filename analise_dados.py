import json
import pandas as pd

from persistencia import ARQUIVO_DADOS


def carregar_dataframes(caminho=ARQUIVO_DADOS):

    with open(caminho, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    df_clientes = pd.DataFrame(
        dados["clientes"],
        columns=["nome", "cpf", "telefone", "salario"]
    )

    df_contas = pd.DataFrame(
        dados["agencia"]["contas"],
        columns=["numero", "tipo", "saldo", "titular_cpf"]
    )

    transacoes = []

    for conta in dados["agencia"]["contas"]:

        for transacao in conta["historico_transacoes"]:

            registro = {
                "conta": conta["numero"],
                "cpf": conta["titular_cpf"],
                "tipo": transacao["tipo"],
                "valor": transacao["valor"],
                "data": transacao["data"],
                "conta_relacionada": transacao["conta_relacionada"]
            }

            transacoes.append(registro)

    df_transacoes = pd.DataFrame(
        transacoes,
        columns=[
            "conta", "cpf", "tipo",
            "valor", "data", "conta_relacionada"
        ]
    )

    df_transacoes["data"] = pd.to_datetime(
        df_transacoes["data"]
    )

    df_transacoes["valor"] = pd.to_numeric(
        df_transacoes["valor"]
    )

    sinais = {
        "Depósito": 1,
        "Saque": -1,
        "Transferência recebida": 1,
        "Transferência enviada": -1,
        "Rendimento": 1,
        "Taxa de manutenção": -1
    }

    df_transacoes["sinal"] = (
        df_transacoes["tipo"].map(sinais)
    )

    if df_transacoes["sinal"].isna().any():
        raise ValueError("Tipo de transação desconhecido.")

    df_transacoes["valor_assinado"] = (
        df_transacoes["valor"] * df_transacoes["sinal"]
    )

    df_transacoes["entradas"] = (
        df_transacoes["valor_assinado"].clip(lower=0)
    )

    df_transacoes["saidas"] = (
        -df_transacoes["valor_assinado"]
    ).clip(lower=0)

    df_transacoes["mes"] = (
        df_transacoes["data"].dt.to_period("M")
    )

    return df_clientes, df_contas, df_transacoes


def distribuicao_contas(df_contas):

    resultado = df_contas.groupby("tipo").size()

    resultado = resultado.reset_index(name="quantidade")

    return resultado

def media_salarial(df_clientes, df_contas):

    dados = df_contas.merge(
        df_clientes,
        left_on="titular_cpf",
        right_on="cpf"
    )

    dados = dados.drop_duplicates(
        subset=["cpf", "tipo"]
    )

    resultado = dados.groupby("tipo")["salario"].mean()

    return resultado.reset_index()

def resumo_mensal(df, mes_final=None):

    if df.empty:
        return pd.DataFrame(
            columns=[
                "mes", "entradas", "saidas",
                "valor_assinado", "saldo"
            ]
        )

    resumo = df.groupby("mes")[
        ["entradas", "saidas", "valor_assinado"]
    ].sum()

    if mes_final is None:
        mes_final = df["mes"].max()

    meses = pd.period_range(
        start=df["mes"].min(),
        end=mes_final,
        freq="M"
    )

    resumo = resumo.reindex(meses, fill_value=0)

    resumo["saldo"] = resumo["valor_assinado"].cumsum()

    resumo.index.name = "mes"

    resumo = resumo.reset_index()

    resumo["mes"] = resumo["mes"].astype(str)

    return resumo

def patrimonio_mensal(df_transacoes):

    df_banco = df_transacoes[
        ~df_transacoes["tipo"].isin([
            "Transferência enviada",
            "Transferência recebida"
        ])
    ].copy()

    mes_final = df_transacoes["mes"].max()

    return resumo_mensal(df_banco, mes_final)

def saldo_mensal_conta(df_transacoes, numero_conta):

    df_conta = df_transacoes[
        df_transacoes["conta"] == numero_conta
    ].copy()

    mes_final = df_transacoes["mes"].max()

    return resumo_mensal(df_conta, mes_final)

def distribuicao_saldo_cliente(df_contas, cpf):

    contas_cliente = df_contas[
        df_contas["titular_cpf"] == cpf
    ]

    resultado = contas_cliente.groupby("tipo")["saldo"].sum()

    return resultado.reset_index()