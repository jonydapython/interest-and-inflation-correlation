import pandas as pd


def tabela_junta()-> pd.DataFrame:

    ficheiros= [
            "dados_iniciais/euribor_3m.csv",
            "dados_iniciais/euribor_6m.csv",
            "dados_iniciais/euribor_12m.csv",
            "dados_iniciais/inflação percentual IHPC.csv",
            ]

    nomes= [
            "Euribor 3m",
            "Euribor 6m",
            "Euribor 12m",
            "Inflação"
            ]

    tabelas={}


    for ficheiro, nome in zip(ficheiros, nomes):
        #ler ficheiros CSV
        df= pd.read_csv(ficheiro)
        #remover a coluna "DATE"
        df= df.drop(columns=["DATE"])
        #alterar nome das colunas
        colunas= df.columns.tolist()
        colunas[1]= nome
        colunas[0]= "Data"
        df.columns= colunas
        #adicionar a tabela ao dicionario
        tabelas[nome]= df


    #criar dataframe apenas com a coluna necessária para fazer merge
    tabela_junta=pd.DataFrame(columns=["Data"])
    #defenir o tipo de dados q a coluna vai ter, para ser possível ordenar
    tabela_junta["Data"] = pd.to_datetime(
        tabela_junta["Data"],
        format="%Y%b"
    )

    #outer merge de todos os dataframes guardados como valores do dicionario
    for df in tabelas.values():
        df["Data"]= pd.to_datetime(df["Data"], format="%Y%b")
        tabela_junta= pd.merge(tabela_junta, df, on= "Data", how= "outer")

    #ordenar por datas
    tabela_junta = tabela_junta.sort_values("Data")

    #eliminar linhas com valores nulos
    tabela_junta= tabela_junta.dropna()

    #manter apenas valores de jan/2000 a dez/2025
    tabela_junta = tabela_junta[
    (tabela_junta["Data"] >= "2000-01-01") &
    (tabela_junta["Data"] <= "2025-12-31")
    ].reset_index(drop= True)

    #mudar formato da data
    tabela_junta["Data"]= tabela_junta["Data"].dt.strftime("%m/%Y")

###### diferença entre cada taxa euribor e a inflação, para cada observação ######
    diferencas= pd.DataFrame() 
    diferencas["Data"]= tabela_junta["Data"]

    for prazo in nomes[0:3]:
        #medir com .abs(), q significa diferença absoluta, para a diferença não ser distorcida por valores negativos
        diferencas[prazo]= (tabela_junta["Inflação"] - tabela_junta[prazo]).abs()


    return tabela_junta, diferencas


def diferencas_acima_da_media(diferencas: pd.DataFrame)-> pd.DataFrame:

    valores_acima_da_media= diferencas.copy()
    colunas_euribor= valores_acima_da_media.columns[1:4]
    medias= valores_acima_da_media[colunas_euribor].mean()

    for i in colunas_euribor:
        valores_acima_da_media[i]= valores_acima_da_media[i].where(valores_acima_da_media[i] >= medias[i])

    return medias, valores_acima_da_media


def correlacao(tabela_junta: pd.DataFrame, tempo: list[int]= [-18, -12, -6, 0, 6, 12, 18]) -> pd.DataFrame:

    valores= tabela_junta.copy()
    pd.to_datetime(valores["Data"], format= "%m/%Y")
    
    prazos= valores.columns[1:4]
    correlacao_pearson= []
    for i in prazos:
        linha= {"Taxa": i}
        for ii in tempo:
            valor_ajustado= valores["Inflação"].shift(ii)
            if ii == 0:
                linha["Inflação do mês"]= valores[i].corr(valor_ajustado, method= "pearson")
            else:    
                linha[f"{ii} meses"]= valores[i].corr(valor_ajustado, method= "pearson")
        correlacao_pearson.append(linha)

    correlacao_pearson= pd.DataFrame(correlacao_pearson)

    return correlacao_pearson



