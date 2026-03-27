import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(page_title="Delivery - Simulación", layout="wide")

# =========================
# FUNCIONES TEÓRICAS
# =========================
def mm1(lmbda, mu):
    if lmbda >= mu:
        return None
    rho = lmbda / mu
    W = 1 / (mu - lmbda)
    Wq = rho / (mu - lmbda)
    return rho, W, Wq


# =========================
# SIMULACIÓN
# =========================
def simular(n, lmbda, mu1, mu2):
    t_llegadas = np.cumsum(np.random.exponential(1/lmbda, n))
    prep = np.random.exponential(1/mu1, n)
    desp = np.random.exponential(1/mu2, n)

    inicio_prep = np.zeros(n)
    fin_prep = np.zeros(n)
    inicio_desp = np.zeros(n)
    fin_desp = np.zeros(n)

    for i in range(n):
        if i == 0:
            inicio_prep[i] = t_llegadas[i]
        else:
            inicio_prep[i] = max(t_llegadas[i], fin_prep[i-1])

        fin_prep[i] = inicio_prep[i] + prep[i]

        if i == 0:
            inicio_desp[i] = fin_prep[i]
        else:
            inicio_desp[i] = max(fin_prep[i], fin_desp[i-1])

        fin_desp[i] = inicio_desp[i] + desp[i]

    df = pd.DataFrame({
        "Llegada": t_llegadas,
        "Inicio Prep": inicio_prep,
        "Fin Prep": fin_prep,
        "Inicio Desp": inicio_desp,
        "Fin Desp": fin_desp
    })

    df["Espera Prep"] = df["Inicio Prep"] - df["Llegada"]
    df["Espera Desp"] = df["Inicio Desp"] - df["Fin Prep"]
    df["Tiempo Total"] = df["Fin Desp"] - df["Llegada"]

    return df


# =========================
# INTERFAZ
# =========================
st.title("🚴 Plataforma Delivery - Simulación")

lmbda = st.sidebar.number_input("Tasa llegada", value=30.0)
mu1 = st.sidebar.number_input("Tasa preparación", value=40.0)
mu2 = st.sidebar.number_input("Tasa despacho", value=36.0)
n = st.sidebar.slider("Pedidos", 50, 500, 100)
umbral = st.sidebar.number_input("Tiempo crítico (min)", value=15.0)

# =========================
# TEÓRICO
# =========================
st.subheader("📊 Resultados teóricos")

prep = mm1(lmbda, mu1)
desp = mm1(lmbda, mu2)

if prep is None or desp is None:
    st.error("Sistema inestable")
else:
    rho1, W1, Wq1 = prep
    rho2, W2, Wq2 = desp

    W_total = (W1 + W2) * 60

    st.write(f"Tiempo preparación: {round(W1*60,2)} min")
    st.write(f"Tiempo despacho: {round(W2*60,2)} min")
    st.write(f"Tiempo total: {round(W_total,2)} min")

    if W_total > umbral:
        st.error("No cumple tiempo objetivo")
    else:
        st.success("Cumple objetivo")

# =========================
# SIMULACIÓN
# =========================
st.subheader("🎲 Simulación")

df = simular(n, lmbda, mu1, mu2)

st.dataframe(df.head())

st.write("Tiempo promedio total (min):",
         round(df["Tiempo Total"].mean()*60, 2))

# =========================
# GRÁFICOS (SIN matplotlib)
# =========================
st.subheader("📈 Distribución tiempos totales")
st.bar_chart(df["Tiempo Total"]*60)

st.subheader("⏳ Esperas")
st.line_chart(df[["Espera Prep", "Espera Desp"]])

# =========================
# MÉTRICAS
# =========================
criticos = (df["Tiempo Total"]*60 > umbral).mean()

st.metric("Pedidos críticos (%)", round(criticos*100,2))

# =========================
# INTERPRETACIÓN
# =========================
st.subheader("🧠 Diagnóstico")

if rho2 > rho1:
    st.warning("Cuello de botella: DESPACHO")
else:
    st.warning("Cuello de botella: PREPARACIÓN")

if criticos > 0.3:
    st.error("Alto porcentaje de pedidos críticos")

st.write("Recomendación: aumentar capacidad del recurso más saturado.")