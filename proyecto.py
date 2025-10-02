import streamlit as st
import numpy as np
from math import log, sqrt, exp
from scipy.stats import norm
from datetime import date

# ---------------------------
# Funciones auxiliares
# ---------------------------
def d1(S, K, T, r, sigma):
    return (log(S/K) + (r + 0.5*sigma**2)*T) / (sigma*sqrt(T))

def d2(S, K, T, r, sigma):
    return d1(S, K, T, r, sigma) - sigma*sqrt(T)

def black_scholes_prob(S, K, T, r, sigma, option_type):
    """Devuelve la probabilidad de terminar ITM"""
    if option_type == "Call":
        return norm.cdf(d2(S, K, T, r, sigma))
    else:  # Put
        return norm.cdf(-d2(S, K, T, r, sigma))

# ---------------------------
# Interfaz Streamlit
# ---------------------------
st.title("📊 Pronosticador de Opciones Financieras")

st.header("1. Datos de la opción")
option_type = st.radio("Tipo de opción:", ["Call", "Put"])
K = st.number_input("Precio de ejercicio (Strike)", min_value=0.0, value=100.0)
expiry = st.date_input("Fecha de vencimiento", min_value=date.today())
prima = st.number_input("Prima pagada (opcional)", min_value=0.0, value=0.0)

st.header("2. Datos del subyacente")
S = st.number_input("Precio actual del subyacente", min_value=0.0, value=100.0)
sigma = st.number_input("Volatilidad esperada (%)", min_value=0.0, value=20.0) / 100
r = st.number_input("Tasa libre de riesgo (%)", min_value=0.0, value=5.0) / 100
div = st.number_input("Dividendos esperados (opcional)", min_value=0.0, value=0.0)

st.header("3. Configuración de pronóstico")
today = date.today()
T = (expiry - today).days / 365.0

if T <= 0:
    st.error("⚠️ La fecha de vencimiento debe ser posterior a hoy.")
else:
    if st.button("Calcular probabilidad de ejercicio"):
        prob_itm = black_scholes_prob(S, K, T, r, sigma, option_type)
        st.success(f"Probabilidad de que la opción termine ITM: {prob_itm*100:.2f}%")

        # Valor esperado bruto
        if option_type == "Call":
            valor_teorico = S*norm.cdf(d1(S,K,T,r,sigma)) - K*exp(-r*T)*norm.cdf(d2(S,K,T,r,sigma))
        else:
            valor_teorico = K*exp(-r*T)*norm.cdf(-d2(S,K,T,r,sigma)) - S*norm.cdf(-d1(S,K,T,r,sigma))

        st.write(f"📈 Valor teórico de la opción (Black-Scholes): {valor_teorico:.2f}")

        if prima > 0:
            ganancia_esperada = valor_teorico - prima
            st.write(f"💵 Ganancia/Pérdida neta esperada: {ganancia_esperada:.2f}")
