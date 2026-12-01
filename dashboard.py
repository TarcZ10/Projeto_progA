import plotly.express as px
import plotly.graph_objects as go
from regressao import calcular_regressao

from analise_dados import (
    carregar_dataframes,
    distribuicao_contas,
    media_salarial,
    patrimonio_mensal,
    saldo_mensal_conta,
    distribuicao_saldo_cliente
)

def grafico_sem_dados(titulo, mensagem):

    fig = go.Figure()

    fig.add_annotation(
        text=mensagem,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(size=18)
    )

    fig.update_layout(
        title=titulo,
        xaxis_visible=False,
        yaxis_visible=False,
        height=350
    )

    return fig


def grafico_tipos_conta(df_contas):

    dados = distribuicao_contas(df_contas)

    fig = px.pie(
        dados,
        names="tipo",
        values="quantidade",
        title="Distribuição dos tipos de conta",
        color="tipo",
        color_discrete_map={
            "Corrente": "#2563eb",
            "Poupança": "#16a34a"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    return fig


def grafico_media_salarial(df_clientes, df_contas):

    dados = media_salarial(df_clientes, df_contas)

    fig = px.bar(
        dados,
        x="tipo",
        y="salario",
        color="tipo",
        title="Média salarial por tipo de conta",
        color_discrete_map={
            "Corrente": "#2563eb",
            "Poupança": "#16a34a"
        },
        labels={
            "tipo": "Tipo de conta",
            "salario": "Salário médio (R$)"
        },
        text_auto=".2f"
    )

    fig.update_traces(textposition="outside")

    fig.update_layout(showlegend=False)

    return fig



def grafico_patrimonio(df_transacoes):

    dados = patrimonio_mensal(df_transacoes)

    fig = px.line(
        dados,
        x="mes",
        y="saldo",
        markers=True,
        title="Evolução mensal do patrimônio bancário",
        labels={
            "mes": "Mês",
            "saldo": "Patrimônio (R$)"
        }
    )

    fig.update_traces(
        line=dict(color="#2563eb", width=3),
        marker=dict(size=8),
        hovertemplate="Mês: %{x}<br>Patrimônio: R$ %{y:.2f}<extra></extra>"
    )

    fig.update_layout(
        yaxis_tickprefix="R$ ",
        hovermode="x unified"
    )

    return fig


def grafico_movimentacoes_banco(df_transacoes):

    dados = patrimonio_mensal(df_transacoes)

    fig = px.bar(
        dados,
        x="mes",
        y=["entradas", "saidas"],
        barmode="group",
        title="Entradas e saídas mensais da agência",
        color_discrete_map={
            "entradas": "#16a34a",
            "saidas": "#dc2626"
        },
        labels={
            "mes": "Mês",
            "value": "Valor (R$)",
            "variable": "Movimentação"
        }
    )

    fig.for_each_trace(
        lambda trace: trace.update(
            name={
                "entradas": "Entradas",
                "saidas": "Saídas"
            }.get(trace.name, trace.name)
        )
    )

    fig.update_layout(
        yaxis_tickprefix="R$ ",
        legend_title_text="Movimentação",
        hovermode="x unified"
    )

    return fig


def grafico_evolucao_saldo(df_transacoes, numero_conta):

    dados = saldo_mensal_conta(
        df_transacoes, numero_conta
    )

    if dados.empty:
        return grafico_sem_dados(
        f"Evolução do saldo - Conta {numero_conta}",
        "Esta conta ainda não possui movimentações."
        )
    
    fig = px.line(
        dados,
        x="mes",
        y="saldo",
        markers=True,
        title=f"Evolução do saldo - Conta {numero_conta}",
        labels={
            "mes": "Mês",
            "saldo": "Saldo (R$)"
        }
    )

    fig.update_traces(
        line=dict(color="#2563eb", width=3),
        marker=dict(size=8),
        hovertemplate="Mês: %{x}<br>Saldo: R$ %{y:.2f}<extra></extra>"
    )

    fig.update_layout(
        yaxis_tickprefix="R$ ",
        hovermode="x unified"
    )

    return fig


def grafico_movimentacoes_conta(df_transacoes, numero_conta):

    dados = saldo_mensal_conta(
        df_transacoes, numero_conta
    )

    if dados.empty:
        return grafico_sem_dados(
        f"Entradas e saídas - Conta {numero_conta}",
        "Esta conta ainda não possui movimentações."
        )

    fig = px.bar(
        dados,
        x="mes",
        y=["entradas", "saidas"],
        barmode="group",
        title=f"Entradas e saídas - Conta {numero_conta}",
        color_discrete_map={
            "entradas": "#16a34a",
            "saidas": "#dc2626"
        },
        labels={
            "mes": "Mês",
            "value": "Valor (R$)",
            "variable": "Movimentação"
        }
    )

    fig.for_each_trace(
        lambda trace: trace.update(
            name={
                "entradas": "Entradas",
                "saidas": "Saídas"
            }.get(trace.name, trace.name)
        )
    )

    fig.update_layout(
        yaxis_tickprefix="R$ ",
        legend_title_text="Movimentação",
        hovermode="x unified"
    )

    return fig


def grafico_distribuicao_saldo(df_contas, cpf):

    dados = distribuicao_saldo_cliente(
        df_contas, cpf
    )

    if dados.empty or dados["saldo"].sum() == 0:
        return grafico_sem_dados(
            "Distribuição do saldo do cliente",
            "Cliente sem saldo disponível."
        )

    fig = px.pie(
        dados,
        names="tipo",
        values="saldo",
        title="Distribuição do saldo do cliente",
        color="tipo",
        color_discrete_map={
            "Corrente": "#2563eb",
            "Poupança": "#16a34a"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "%{label}<br>"
            "Saldo: R$ %{value:.2f}<br>"
            "Percentual: %{percent}"
            "<extra></extra>"
        )
    )


    return fig


def grafico_regressao(df_transacoes, numero_conta):

    analise = calcular_regressao(
        df_transacoes, numero_conta
    )

    if analise is None:
        return grafico_sem_dados(
            "Regressão linear",
            "Histórico insuficiente para regressão."
        )

    dados = analise["dados"]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=dados["mes"],
            y=dados["saldo"],
            mode="lines+markers",
            name="Saldo histórico",
            line=dict(color="#2563eb", width=3)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=dados["mes"],
            y=dados["saldo_estimado"],
            mode="lines",
            name="Regressão linear",
            line=dict(
                color="#dc2626",
                width=3,
                dash="dash"
            )
        )
    )

    fig.update_layout(
        title=f"Regressão linear - Conta {numero_conta}",
        xaxis_title="Mês",
        yaxis_title="Saldo (R$)",
        yaxis_tickprefix="R$ ",
        hovermode="x unified"
    )

    r2 = analise["r2"]

    if r2 is None:
        texto_r2 = "Não definido"
    else:
        texto_r2 = f"{r2:.4f}"

    fig.add_annotation(
        text=(
            f"Tendência: {analise['tendencia']}<br>"
            f"Variação mensal: R$ "
            f"{analise['coeficiente_angular']:.2f}<br>"
            f"Intercepto: R$ {analise['intercepto']:.2f}"
            f" | R²: {texto_r2}"
        ),
        x=0,
        y=1.05,
        xref="paper",
        yref="paper",
        xanchor="left",
        yanchor="bottom",
        align="left",
        showarrow=False
    )

    fig.update_layout(
        margin=dict(t=150)
    )

    return fig

def converter_graficos_html(figuras):

    graficos = []

    for i, fig in enumerate(figuras):

        html = fig.to_html(
            full_html=False,
            include_plotlyjs=(i == 0)
        )

        graficos.append(html)

    return graficos


def gerar_graficos_gerente():

    df_clientes, df_contas, df_transacoes = (
        carregar_dataframes()
    )

    figuras = [
        grafico_tipos_conta(df_contas),

        grafico_media_salarial(
            df_clientes, df_contas
        ),

        grafico_patrimonio(df_transacoes),

        grafico_movimentacoes_banco(df_transacoes)
    ]

    return converter_graficos_html(figuras)



def gerar_graficos_conta(numero_conta, cpf):

    df_clientes, df_contas, df_transacoes = (
        carregar_dataframes()
    )

    figuras = [
        grafico_evolucao_saldo(
            df_transacoes, numero_conta
        ),

        grafico_movimentacoes_conta(
            df_transacoes, numero_conta
        ),

        grafico_distribuicao_saldo(
            df_contas, cpf
        ),

        grafico_regressao(
            df_transacoes, numero_conta
        )
    ]

    return converter_graficos_html(figuras)





if __name__ == "__main__":

    df_clientes, df_contas, df_transacoes = (
        carregar_dataframes()
    )

    fig = grafico_regressao(df_transacoes, 1)

    fig.show()





