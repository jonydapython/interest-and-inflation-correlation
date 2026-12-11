
import pandas as pd
from openpyxl.drawing.image import Image
from openpyxl.utils import get_column_letter

from tabelas import tabela_junta, diferencas_acima_da_media, correlacao
from graficos import grafico_inicial, grafico_acima_da_media, grafico_correlacao, tabela_grafico_final


if __name__ == "__main__":
##### transformação dos dados ######
    tabela_junta, diferencas = tabela_junta()
    medias, valores_acima_da_media = diferencas_acima_da_media(diferencas)
    pearson= correlacao(tabela_junta)
    correlacao_pearson= correlacao(tabela_junta)


    grafico_inicial, caminho_grafico= grafico_inicial(tabela_junta)
    grafico_acima_da_media, caminho_grafico_acima_da_media= grafico_acima_da_media(valores_acima_da_media)
    grafico_correlacao, caminho_grafico_correlacao= grafico_correlacao(correlacao_pearson)
    tabela_grafico_final, caminho_tabela_grafico_final= tabela_grafico_final(tabela_junta, correlacao_pearson) 


##### exportar para ficheiro.xlsx (= workbook) ######
    with pd.ExcelWriter("resultados/Interest & Inflation Correlation.xlsx", engine= "openpyxl", mode= "w") as writer:
        tabela_junta.to_excel(writer, sheet_name= "Dados iniciais", startrow= 1, startcol=1, index= False)
        
        valores_acima_da_media.to_excel(writer, sheet_name= "Euribor acima da média", startrow=1, startcol=1, index= False)
    
        pearson.to_excel(writer, sheet_name= "Correlação de Pearson", startrow= 1, startcol= 1, index= False)

        ws= writer.sheets["Dados iniciais"]
        grafico_inicial= Image(caminho_grafico)
        ws.add_image(grafico_inicial, f"{get_column_letter(ws.max_column + 2)}2")
        
        ws= writer.sheets["Euribor acima da média"]
        grafico_acima_da_media= Image(caminho_grafico_acima_da_media)
        ws.add_image(grafico_acima_da_media, f"{get_column_letter(ws.max_column + 2)}2")
        
        ws= writer.sheets["Correlação de Pearson"]
        grafico_correlacao= Image(caminho_grafico_correlacao)
        ws.add_image(grafico_correlacao, f"{get_column_letter(ws.max_column + 2)}2")

        ws = writer.book.create_sheet("Conclusões finais")
        tabela_grafico_final = Image(caminho_tabela_grafico_final)
        ws.add_image(tabela_grafico_final, "B2")
        




