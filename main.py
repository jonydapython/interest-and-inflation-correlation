import openpyxl
from openpyxl.cell import Cell
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd

from graficos import grafico_acima_da_media, grafico_correlacao, grafico_inicial, tabela_grafico_final
from tabelas import correlacao, diferencas_acima_da_media, tabela_junta


def formatar_tabela_excel(
    ficheiro_xlsx: str,
    nome_da_folha: str,
    startrow: int = 1,
    startcol: int = 1,
    indice: bool = False,
) -> None:
    # formats the header cells with bold white text over a dark blue fill, aligned to the right
    def format_cabecalho(celula: Cell) -> None:
        celula.font = Font(
            name="Calibri",
            size=11,
            bold=True,
            color="FFFFFF",
        )
        celula.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid",
        )
        celula.alignment = Alignment(
            horizontal="right",
            vertical="center",
        )

    # formats the index column cells with bold white text over a dark blue fill, aligned to the left
    def format_indice(celula: Cell) -> None:
        celula.font = Font(
            name="Calibri",
            size=11,
            bold=True,
            color="FFFFFF",
        )
        celula.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid",
        )
        celula.alignment = Alignment(
            horizontal="left",
            vertical="center",
        )

    # formats the data body cells with regular black text, aligned to the right
    def format_corpo(celula: Cell) -> None:
        celula.font = Font(
            name="Calibri",
            size=10,
            bold=False,
            color="000000",
        )
        celula.alignment = Alignment(
            horizontal="right",
            vertical="center",
        )

    # loads the existing workbook and selects the target worksheet
    wb = openpyxl.load_workbook(ficheiro_xlsx)
    ws = wb[nome_da_folha]

    # converts 0-based pandas offsets to 1-based openpyxl row and column indices
    linha_inicial = startrow + 1
    coluna_inicial = startcol + 1

    maior_comprimento_indice = 0
    maior_comprimento_cabecalho_corpo = 0

    # iterates through the populated table range to apply cell styles and measure max text lengths
    for i in range(linha_inicial, ws.max_row + 1):
        for ii in range(coluna_inicial, ws.max_column + 1):
            celula = ws.cell(row=i, column=ii)
            comprimento_da_celula = len(str(celula.value or ""))

            if indice and ii == coluna_inicial:
                format_indice(celula)
                if comprimento_da_celula > maior_comprimento_indice:
                    maior_comprimento_indice = comprimento_da_celula
            elif i == linha_inicial:
                format_cabecalho(celula)
                if comprimento_da_celula > maior_comprimento_cabecalho_corpo:
                    maior_comprimento_cabecalho_corpo = comprimento_da_celula
            else:
                format_corpo(celula)
                if comprimento_da_celula > maior_comprimento_cabecalho_corpo:
                    maior_comprimento_cabecalho_corpo = comprimento_da_celula

    # adjusts column widths with padding based on the longest cell value in each group
    for ii in range(coluna_inicial, ws.max_column + 1):
        letra_coluna = get_column_letter(ii)
        if indice and ii == coluna_inicial:
            ws.column_dimensions[letra_coluna].width = maior_comprimento_indice + 4
        else:
            ws.column_dimensions[letra_coluna].width = maior_comprimento_cabecalho_corpo + 4

    # saves the formatting changes back to the workbook
    wb.save(ficheiro_xlsx)


if __name__ == "__main__":
    ##### ETL pipeline ######
    tabela_junta, diferencas = tabela_junta()
    medias, valores_acima_da_media = diferencas_acima_da_media(diferencas)
    pearson = correlacao(tabela_junta)
    correlacao_pearson = pearson

    grafico_inicial_ax, caminho_grafico = grafico_inicial(tabela_junta)
    grafico_acima_da_media_ax, caminho_grafico_acima_da_media = grafico_acima_da_media(valores_acima_da_media)
    grafico_correlacao_ax, caminho_grafico_correlacao = grafico_correlacao(correlacao_pearson)
    tabela_grafico_final_fig, caminho_tabela_grafico_final = tabela_grafico_final(tabela_junta, correlacao_pearson)

    ##### export to .xlsx (= workbook) ######
    caminho_excel = "resultados/Interest & Inflation Correlation.xlsx"
    startrow = 1
    startcol = 1

    with pd.ExcelWriter(caminho_excel, engine="openpyxl", mode="w") as writer:
        # writes the merged initial dataset to its dedicated worksheet
        tabela_junta.to_excel(writer, sheet_name="Dados iniciais", startrow=startrow, startcol=startcol, index=False)

        # writes the filtered above-average differences to its dedicated worksheet
        valores_acima_da_media.to_excel(
            writer, sheet_name="Euribor acima da média", startrow=startrow, startcol=startcol, index=False
        )

        # writes the lagged Pearson correlation table to its dedicated worksheet
        pearson.to_excel(writer, sheet_name="Correlação de Pearson", startrow=startrow, startcol=startcol, index=False)

        # embeds the initial chart next to the data table
        ws = writer.sheets["Dados iniciais"]
        img_inicial = Image(caminho_grafico)
        ws.add_image(img_inicial, f"{get_column_letter(ws.max_column + 2)}2")

        # embeds the scatter chart of values above the mean next to the table
        ws = writer.sheets["Euribor acima da média"]
        img_acima_da_media = Image(caminho_grafico_acima_da_media)
        ws.add_image(img_acima_da_media, f"{get_column_letter(ws.max_column + 2)}2")

        # embeds the correlation bar chart next to the Pearson table
        ws = writer.sheets["Correlação de Pearson"]
        img_correlacao = Image(caminho_grafico_correlacao)
        ws.add_image(img_correlacao, f"{get_column_letter(ws.max_column + 2)}2")

        # creates a final conclusions sheet and embeds the combined chart and table image
        ws = writer.book.create_sheet("Conclusões finais")
        img_final = Image(caminho_tabela_grafico_final)
        ws.add_image(img_final, "B2")

    # applies table formatting to each exported worksheet after the writer closes and saves the file
    formatar_tabela_excel(caminho_excel, "Dados iniciais", startrow=startrow, startcol=startcol, indice=False)
    formatar_tabela_excel(caminho_excel, "Euribor acima da média", startrow=startrow, startcol=startcol, indice=False)
    formatar_tabela_excel(caminho_excel, "Correlação de Pearson", startrow=startrow, startcol=startcol, indice=False)
