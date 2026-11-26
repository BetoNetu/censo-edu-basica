from pathlib import Path

import pandas as pd

ROOT=Path(__file__).parent.parent.parent
OUTDIR=ROOT/"out"
OUTDIR.mkdir(parents=True,exist_ok=True,)

quant_header_names=[
"QT_MAT_INF",
"QT_MAT_INF_CRE",
"QT_MAT_INF_PRE",
"QT_MAT_FUND",
"QT_MAT_FUND_AI",
"QT_MAT_FUND_AF",
"QT_MAT_EJA",
"QT_MAT_EJA_FUND",
"QT_MAT_EJA_MED",
]

range_years=range(2016,2025+1)
# iterator
def main() -> None:
    final_csv=OUTDIR/"out.csv"
    by_mun={}
    for y in range_years:
        by_mun=process(y, by_mun)
    out_df=pd.DataFrame(by_mun.values())
    out_df.to_csv(
        final_csv,
        sep=";",
        encoding="utf-8",
        quoting=1,
        index=False
    )

    with open(final_csv,'r') as r:
        lines_list=r.readlines()
    lines_list[0]=lines_list[0].replace("QT_MAT","MATRIC").replace("FUND","EF")\
        .replace("_AI","I").replace("_AF","II").replace("MED","EM")

    with open(final_csv,'w') as w:
        w.writelines(lines_list)

def process(year:int, by_mun:dict) ->  dict:
    """Processa e filra os CSVs dos microdados"""
    print(f"Going for {year}")
    raw_path=ROOT/"data"/f"microdados_ed_basica_{year}.csv"
    df_raw=pd.read_csv(raw_path,sep=';', encoding="latin-1", on_bad_lines="warn", low_memory=False)
    # ------
    # Filter 
    # ------
    # Baseados nos nomes e valroes dos rótulos dados em
    # data/dicionário_dados_ed_basica.xlsx
    # (Arquivo renomeado que tem origem em 
    # microdados_ed_basica_ano/Anexos/dicionário_dados_educaç╞o_básica.xlsx -
    # após descompactar o zip do ano)

    # Código do RS é 43
    df_rs:pd.DataFrame=df_raw[df_raw["CO_UF"]==43]
    """Escolas Gaúchas"""

    # 3 são as escolas municipais
    df_municipal_schools:pd.DataFrame=df_rs[df_rs["TP_DEPENDENCIA"] == 3]
    """Escolas Públicas Municipais Gaúchas"""
    
    # Gambiarra pq o MEC mudou a organização das tabelas
    df_municipal_schools_working=df_municipal_schools
    if year != 2025:
        # 1 são as escolas que funcionam
        df_municipal_schools_working:pd.DataFrame=df_municipal_schools[df_municipal_schools["TP_SITUACAO_FUNCIONAMENTO"] == 1]
        """Escolas Públicas Municipais Gaúchas em Funcionamento"""

    # Lista dos Header names que importam
    h_matter_list=["NO_MUNICIPIO", "CO_ENTIDADE"] # Código da Escola
    """Headers que importam:
    Nome do Município,
    Código da escola,
    Dados sobre matrículas
    """

    for h in quant_header_names:
        h_matter_list.append(h)  # noqa: PERF402
    
    # Salvar campos que importam (Nome, código da escola e dados das matrículas)
    df_data_importa:pd.DataFrame=df_municipal_schools_working.loc[:,h_matter_list]
    """Data Frame dos Dados que importam"""

    for m in df_data_importa['NO_MUNICIPIO'].unique():
        out_dict=by_mun.setdefault(m, {"MUN": m})
        df_mun:pd.DataFrame= df_data_importa[df_data_importa["NO_MUNICIPIO"]==m]
        for h in quant_header_names:
            out_dict[f"{h}_{year}"] = int(pd.to_numeric(df_mun[h], errors="coerce").fillna(0).sum())

    return by_mun

if __name__ == "__main__":
    main()