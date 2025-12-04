import pandas as pd

# ---------------------------
# CONFIGURAÇÕES DO PROCESSO
# ---------------------------
DATAS_VENCIMENTO = [5, 10, 15, 20, 25]

# ---------------------------
# FUNÇÃO PRINCIPAL
# ---------------------------

def ajustar_curva_vencimentos(caminho_excel, aba=0, salvar_como="resultado_ajustado.xlsx"):
    # Carrega o arquivo
    df = pd.read_excel(caminho_excel, sheet_name=aba)

    # Garante que a coluna Data é datetime
    df['Data'] = pd.to_datetime(df['Data'], dayfirst=True)

    # Coluna que vamos preencher
    df["Curva Vencimentos"] = df["Curva"].copy()

    # Agrupar por bloco (semana do mês)
    for bloco, grupo in df.groupby("Bloco"):
        # Índices das linhas deste bloco
        idx = grupo.index
        
        # Datas do bloco
        grupo_datas = grupo['Data'].dt.day
        
        # Valores da curva
        grupo_curvas = grupo['Curva']
        
        # Maior valor do bloco
        max_curva = grupo_curvas.max()
        
        # Encontrar TODAS as datas onde ocorre o pico
        linhas_pico = grupo_curvas[grupo_curvas == max_curva].index
        
        # Verificar se algum pico está numa data de vencimento
        pico_em_vencimento = False
        for i in linhas_pico:
            dia = df.loc[i, "Data"].day
            if dia in DATAS_VENCIMENTO:
                pico_em_vencimento = True
                break
        
        # Regra 1 e 3: se já tem pico no vencimento → segue
        if pico_em_vencimento:
            continue
        
        # Caso contrário, temos que trocar valores
        # Identificar qual vencimento existe dentro deste bloco
        datas_venc_bloco = [dia for dia in grupo_datas if dia in DATAS_VENCIMENTO]
        
        if len(datas_venc_bloco) == 0:
            # Se o bloco não tiver um vencimento, não há troca possível
            # Apenas continua (ou você pode escolher definir outra regra)
            continue
        
        # Como regra do cliente: cada bloco tem no máximo 1 vencimento
        vencimento_dia = datas_venc_bloco[0]
        
        # Linha da data de vencimento
        linha_venc = grupo[grupo['Data'].dt.day == vencimento_dia].index[0]
        
        # Linha da data com o pico (pegamos a primeira se houver mais de uma)
        linha_pico = linhas_pico[0]

        # ----------------------------
        # EXECUTAR TROCA DOS VALORES
        # ----------------------------
        valor_pico = df.loc[linha_pico, "Curva"]
        valor_venc = df.loc[linha_venc, "Curva"]

        # Coluna ajustada "Curva Vencimentos"
        df.loc[linha_pico, "Curva Vencimentos"] = valor_venc
        df.loc[linha_venc, "Curva Vencimentos"] = valor_pico

    # Salvar arquivo
    df.to_excel(salvar_como, index=False)
    print(f"Arquivo salvo como: {salvar_como}")

    return df


# ---------------------------
# EXECUÇÃO — EXEMPLO
# ---------------------------

# caminho relativo (funciona se você estiver em ~/github/ajuste_curva_data_vencimento)
ajustar_curva_vencimentos("Ajuste de Curva por Data de vencimento.xlsx")

# caminho absoluto
ajustar_curva_vencimentos("/home/vborges/github/ajuste_curva_data_vencimento/Ajuste de Curva por Data de vencimento.xlsx")

