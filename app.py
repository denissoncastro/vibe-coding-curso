import csv
from datetime import date
from pathlib import Path

import streamlit as st


ARQUIVO_GASTOS = Path(__file__).parent / "gastos.csv"
CAMPOS_CSV = ["Categoria", "Valor (R$)", "Data"]


def carregar_gastos():
    if not ARQUIVO_GASTOS.exists():
        return []

    with ARQUIVO_GASTOS.open("r", newline="", encoding="utf-8") as arquivo:
        return [
            {
                "Categoria": linha["Categoria"],
                "Valor (R$)": float(linha["Valor (R$)"]),
                "Data": date.fromisoformat(linha["Data"]),
            }
            for linha in csv.DictReader(arquivo)
        ]


def salvar_gastos(gastos):
    with ARQUIVO_GASTOS.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS_CSV)
        escritor.writeheader()
        for gasto in gastos:
            escritor.writerow(
                {
                    "Categoria": gasto["Categoria"],
                    "Valor (R$)": f"{gasto['Valor (R$)']:.2f}",
                    "Data": gasto["Data"].isoformat(),
                }
            )


st.title("Meus gastos")

if "gastos" not in st.session_state:
    st.session_state.gastos = carregar_gastos()

with st.form("formulario_gasto"):
    categoria = st.text_input("Categoria", placeholder="Ex.: alimentação")
    valor = st.number_input("Valor (R$)", min_value=0.01, step=0.01, format="%.2f")
    data = st.date_input("Data")
    adicionar = st.form_submit_button("Adicionar gasto")

if adicionar:
    if categoria.strip():
        st.session_state.gastos.append(
            {"Categoria": categoria.strip(), "Valor (R$)": valor, "Data": data}
        )
        salvar_gastos(st.session_state.gastos)
    else:
        st.warning("Digite uma categoria antes de adicionar o gasto.")

if st.session_state.gastos and st.button("Limpar tudo"):
    st.session_state.gastos = []
    salvar_gastos(st.session_state.gastos)

if st.session_state.gastos:
    st.subheader("Gastos registrados")
    st.dataframe(st.session_state.gastos)

    total = sum(gasto["Valor (R$)"] for gasto in st.session_state.gastos)
    st.metric("Total gasto", f"R$ {total:.2f}")

    totais_por_categoria = {}
    for gasto in st.session_state.gastos:
        categoria = gasto["Categoria"]
        totais_por_categoria[categoria] = (
            totais_por_categoria.get(categoria, 0) + gasto["Valor (R$)"]
        )

    st.subheader("Gastos por categoria")
    dados_grafico = {
        "Categoria": list(totais_por_categoria.keys()),
        "Total gasto": list(totais_por_categoria.values()),
    }
    st.bar_chart(
        dados_grafico,
        x="Categoria",
        y="Total gasto",
        color="Categoria",
    )
else:
    st.info("Adicione seu primeiro gasto para ver a lista, o total e o gráfico.")