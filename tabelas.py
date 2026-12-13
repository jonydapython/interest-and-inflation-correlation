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
        # read the .csv files
        df= pd.read_csv(ficheiro)
        # remove the "DATE" column 
        df= df.drop(columns=["DATE"])
        # obtains a list containing the column names
        colunas= df.columns.tolist()
        #replaces the values of the "colunas" list
        colunas[1]= nome
        colunas[0]= "Data"
        # replaces the columns names with the replaced values
        df.columns= colunas
        # stores a key (the "nome" string) and a value (the datafarme) inside de "tabelas" dictionary
        tabelas[nome]= df
        
        
        
    # creates a dataframe with no content, just a header named "Data"
    tabela_junta=pd.DataFrame(columns=["Data"])
    # sets the format to date format, for the content of the "Data" column
    tabela_junta["Data"] = pd.to_datetime(
        tabela_junta["Data"],
        format="%Y%b"
    )


    for df in tabelas.values():
    # sets the format to date format, for 1 column in all the dataframes stored in the "tabelas" dictionary
        df["Data"]= pd.to_datetime(df["Data"], format="%Y%b")
    # performs an OUTER MERGE between the dataframes from "tabelas" and the "tabela_junta" dataframe
        tabela_junta= pd.merge(tabela_junta, df, on= "Data", how= "outer")

    # orders by date
    tabela_junta = tabela_junta.sort_values("Data")

    # drops any line line containing "NaN" (not a number)
    tabela_junta= tabela_junta.dropna()

    # keeps only the lines that meet the conditions, then resets the index
    tabela_junta = tabela_junta[
    (tabela_junta["Data"] >= "2000-01-01") &
    (tabela_junta["Data"] <= "2025-12-31")
    ].reset_index(drop= True)

    # changes the date format
    tabela_junta["Data"]= tabela_junta["Data"].dt.strftime("%m/%Y")

	# creates the "diferencas" dataframe, to measure the difference between the inflation and euribor, for each observation, the difference is registered with its absolute value, to guarantee the real difference
    diferencas= pd.DataFrame() 
    diferencas["Data"]= tabela_junta["Data"]

    for prazo in nomes[0:3]:

        diferencas[prazo]= (tabela_junta["Inflação"] - tabela_junta[prazo]).abs()


    return tabela_junta, diferencas


def diferencas_acima_da_media(diferencas: pd.DataFrame)-> pd.DataFrame:
	# receives the dataframe and makes a copy of it, named "diferencas_acima_da_media"; then creates another dataframe derived from that copy, with the goal of calculating the mean for each euribor rate
    valores_acima_da_media= diferencas.copy()
    colunas_euribor= valores_acima_da_media.columns[1:4]
    medias= valores_acima_da_media[colunas_euribor].mean()

	# populates the "valores_acima_da_media" dataframe, only where the condition is met
    for i in colunas_euribor:
        valores_acima_da_media[i]= valores_acima_da_media[i].where(valores_acima_da_media[i] >= medias[i])

    return medias, valores_acima_da_media


def correlacao(tabela_junta: pd.DataFrame, tempo: list[int]= [-18, -12, -6, 0, 6, 12, 18]) -> pd.DataFrame:
	# copies the dataframe received as an argument, converts the "Data" column of that dataframe to date format
    valores= tabela_junta.copy()
    pd.to_datetime(valores["Data"], format= "%m/%Y")
    # creates another dataframe, derived from the inputed dataframe, and a list
    # a for loop nested inside another for loop populates the list with with values regarding the pearson correlation's formula for diferent time shifts (list[int]= [-18, -12, -6, 0, 6, 12, 18], the values correspond to the shift in months)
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
