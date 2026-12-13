import matplotlib.ticker as ticker
import matplotlib.pyplot as plt
import pandas as pd

def grafico_inicial(tabela_junta)-> tuple[plt.Axes, str]:

    # plots a line chart comparing the three Euribor maturities and inflation over time
    grafico_inicial = tabela_junta.plot(
        x="Data",
        y=["Euribor 3m", "Euribor 6m", "Euribor 12m", "Inflação"],
        kind="line",
        figsize=(10, 5),
    )

    # sets annual x-axis ticks and rotates labels for readability
    tick_pos = list(range(0, len(tabela_junta) -1, 12))
    grafico_inicial.set_xticks(tick_pos)
    grafico_inicial.set_xticklabels(tabela_junta["Data"].iloc[tick_pos], rotation=45, ha="center")

    # sets y-axis major grid steps to 0.5
    grafico_inicial.yaxis.set_major_locator(ticker.MultipleLocator(0.5))

    # cleans axis labels, adds horizontal margins and a subtle grid
    grafico_inicial.set_xlabel("")
    grafico_inicial.set_ylabel("")
    grafico_inicial.margins(x= 0.02)
    grafico_inicial.grid(True, alpha= 0.3)
    plt.tight_layout()
    # saves the initial chart to disk and returns the axes object and file path
    caminho_grafico_inicial="resultados/gráfico inicial.png"
    plt.savefig(caminho_grafico_inicial)
    return grafico_inicial, caminho_grafico_inicial



def grafico_acima_da_media(valores_acima_da_media)-> tuple[plt.Axes, str]:

    # copies the filtered dataset and parses the date column into datetime objects
    grafico_acima_da_media= valores_acima_da_media.copy()

    datas= pd.to_datetime(grafico_acima_da_media["Data"], format="%m/%Y")
    prazos = ["Euribor 3m", "Euribor 6m", "Euribor 12m"]

    fig, ax = plt.subplots(figsize=(13, 7))

    # Deslocamento em dias para colocar as 3 barras lado a lado em cada mês
    offsets = [-7, 0, 7]
    # plots scatter points for each Euribor rate where values met the above-average filter
    for prazo in prazos:
        ax.scatter(
            datas,
            valores_acima_da_media[prazo],
            s=7,
            alpha=0.85,
            label=prazo,
        )

    # configures axis label, legend and layout, then saves and returns the figure path
    ax.set_ylabel("Valor")
    ax.legend()
    plt.tight_layout()
    caminho_grafico_acima_da_media="resultados/gráfico acima da média.png"
    plt.savefig(caminho_grafico_acima_da_media)
    return ax, caminho_grafico_acima_da_media



def grafico_correlacao(correlacao_pearson: pd.DataFrame)-> tuple[plt.Axes, str]:

    # sets the rate name as index and transposes so time shifts sit on the x-axis
    grafico_correlacao= correlacao_pearson.copy()
    grafico_correlacao= grafico_correlacao.set_index("Taxa").T    

    fig, ax= plt.subplots(figsize=(8, 5))
    grafico_correlacao.plot(kind="bar", ax= ax)

    # adds a zero reference line, formats axes and y-axis limits, then saves the chart
    ax.axhline(0, linestyle="--", linewidth=0.8)
    ax.set_xlabel("")
    ax.set_ylabel("Correlação de Pearson")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(True, axis="y", alpha=0.3)
    ax.set_ylim(0, 1) 

    plt.tight_layout()
    caminho_grafico_barras = "resultados/gráfico barras correlação.png"
    plt.savefig(caminho_grafico_barras)
    return ax, caminho_grafico_barras


def tabela_grafico_final(
    tabela_junta: pd.DataFrame, correlacao_pearson: pd.DataFrame) -> tuple[plt.Figure, str]:
#considerei q apenas uma correlacao superior a 0.6 para todas as taxas euribor justificaria uma análise da variação da sensibilidade entao fiz essa análise apenas para "12 meses depois"
    df= tabela_junta.copy()
    inflacao_12m= df["Inflação"].shift(12)
    prazos= df.columns[1:4]
    resultados= []

    # computes regression slope and Pearson correlation against 12-month shifted inflation for each rate
    for i in prazos:
        dados= pd.DataFrame(
            {"Inflação": inflacao_12m, "Taxa": df[i]}
        ).dropna()
        x= dados["Inflação"]
        y= dados["Taxa"]

        declive= x.cov(y) / x.var()
        resultados.append(
            {
                "Taxa": i,
                "Declive (12 meses)": declive,
                "Correlação Pearson": x.corr(y),
            }
        )

    resultados= pd.DataFrame(resultados)

# criar dataframe com diff() e shift(12) na inflação para mostrar as variações pela diferença
    df_12m = (
        pd.DataFrame(
            {
                "Data": pd.to_datetime(df["Data"], format="%m/%Y"),
                "Inflação (12m)": inflacao_12m.diff(),
                "Euribor 3m": df["Euribor 3m"].diff(),
                "Euribor 6m": df["Euribor 6m"].diff(),
                "Euribor 12m": df["Euribor 12m"].diff(),
            }
        )
        .dropna()
        .set_index("Data")
    )    # transformar esse dataframe num plot do tipo "line" e adicionar essa plot e a tabela "resultados" na mesma imagem
    fig, (ax_plot, ax_tab) = plt.subplots(
        2, 1, figsize=(10, 7), gridspec_kw={"height_ratios": [2.2, 1]}
    )
    df_12m.plot(kind="line", ax=ax_plot)
    ax_plot.grid(True, alpha=0.3)

    # formats numeric columns to 4 decimal places and renders the summary table below the line chart
    ax_tab.axis("off")
    tab_fmt = resultados.copy()
    for col in ["Declive (12 meses)", "Correlação Pearson"]:
        tab_fmt[col] = tab_fmt[col].map(lambda v: f"{v:.4f}")
    ax_tab.table(
        cellText=tab_fmt.values,
        colLabels=tab_fmt.columns,
        loc="center",
        cellLoc="center",
    )

    # saves the combined figure and returns it together with its output path
    caminho = "resultados/tabela_e_grafico_linhas.png"
    plt.tight_layout()
    plt.savefig(caminho)

    return fig, caminho
