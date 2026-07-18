import os
import glob
import pandas as pd
import matplotlib.pyplot as plt

def buscar_archivo_datos():
    """Busca dinámicamente el archivo CSV de composición corporal en la carpeta."""
    # Toma el primer CSV que haya
    todos_los_csv = glob.glob("*.csv")
    if todos_los_csv:
        return todos_los_csv[0]

    return None

def graficar_cuatro_indices():
    # 1. Localizar el archivo de datos de forma dinámica
    archivo_csv = buscar_archivo_datos()

    if not archivo_csv:
        print("[ERROR] No se encontró ningún archivo .csv en esta carpeta.")
        print("Asegurate de colocar tu archivo de exportación de Zepp al lado de este script.")
        return

    print(f"[INFO] Leyendo base de datos biométrica desde: {archivo_csv}")
    df = pd.read_csv(archivo_csv)

    # 2. Mapeo adaptativo de columnas (Soporta esquemas en inglés de Zepp y español genérico)
    col_fecha = None
    col_peso = None
    col_grasa = None
    col_musculo = None
    col_visceral = None

    for col in df.columns:
        c_lower = col.lower()
        if 'time' in c_lower or 'date' in c_lower or 'fecha' in c_lower:
            col_fecha = col
        elif 'weight' in c_lower or 'peso' in c_lower:
            col_peso = col
        elif 'fatrate' in c_lower or 'grasa' in c_lower:
            col_grasa = col
        elif 'musclerate' in c_lower or 'musculo' in c_lower:
            col_musculo = col
        elif 'visceral' in c_lower:
            col_visceral = col

    # Validar que existan las columnas necesarias para el renderizado de los 4 paneles
    if not col_fecha or not col_grasa or not col_musculo or not col_visceral or not col_peso:
        print(f"[ERROR] El formato del archivo no contiene los 4 índices necesarios. Columnas detectadas: {list(df.columns)}")
        return

    # 3. Canal de limpieza y normalización de tipos de datos (Data Pipeline)
    df[col_fecha] = pd.to_datetime(df[col_fecha], errors='coerce')
    df = df.dropna(subset=[col_fecha])
    df = df.sort_values(by=col_fecha)

    # Convertir métricas a tipos numéricos puros para el procesamiento estable
    columnas_a_convertir = [col_peso, col_grasa, col_musculo, col_visceral]
    for col_metrica in columnas_a_convertir:
        if col_metrica:
            df[col_metrica] = pd.to_numeric(df[col_metrica], errors='coerce')

    df = df.dropna(subset=[col_grasa, col_musculo, col_visceral, col_peso])

    # 4. Filtro dinámico de valores atípicos (Elimina errores de balanza usando la mediana)
    mediana_peso = df[col_peso].median()
    df = df[(df[col_peso] > mediana_peso * 0.5) & (df[col_peso] < mediana_peso * 1.35)]

    # 5. Estructurar la cuadrícula de 4 sub-gráficos que comparten de forma estricta el eje X
    fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(12, 11), sharex=True)

    # ─── GRÁFICO 1: PORCENTAJE DE GRASA CORPORAL ───
    ax1.plot(df[col_fecha], df[col_grasa], label='Grasa Corporal (%)', color='#ff6b6b', linewidth=2, marker='o', markersize=3)
    ax1.set_title('Historial de Composición Corporal', fontsize=14, fontweight='bold', pad=15)
    ax1.set_ylabel('Grasa (%)', fontsize=11)
    ax1.grid(True, linestyle='--', alpha=0.5)
    ax1.legend(loc='upper right', frameon=True, facecolor='white')

    # ─── GRÁFICO 2: PORCENTAJE DE MASA MUSCULAR ───
    ax2.plot(df[col_fecha], df[col_musculo], label='Masa Muscular (%)', color='#51cf66', linewidth=2, marker='^', markersize=3)
    ax2.set_ylabel('Músculo (%)', fontsize=11)
    ax2.grid(True, linestyle='--', alpha=0.5)
    ax2.legend(loc='upper right', frameon=True, facecolor='white')

    # ─── GRÁFICO 3: NIVEL DE GRASA VISCERAL ───
    ax3.plot(df[col_fecha], df[col_visceral], label='Grasa Visceral (Nivel)', color='#cc5de8', linewidth=2, marker='s', markersize=3)
    ax3.fill_between(df[col_fecha], df[col_visceral], alpha=0.1, color='#cc5de8')
    ax3.set_ylabel('Grasa Visceral', fontsize=11)
    ax3.grid(True, linestyle='--', alpha=0.5)
    ax3.legend(loc='upper right', frameon=True, facecolor='white')

    # ─── GRÁFICO 4: EVOLUCIÓN DEL PESO NETO ───
    ax4.plot(df[col_fecha], df[col_peso], label='Peso Corporal (kg)', color='#339af0', linewidth=2, marker='d', markersize=3)
    ax4.set_xlabel('Línea de Tiempo (Años)', fontsize=12)
    ax4.set_ylabel('Peso (kg)', fontsize=11)
    ax4.grid(True, linestyle='--', alpha=0.5)
    ax4.legend(loc='upper right', frameon=True, facecolor='white')

    # 6. Optimización del espaciado interno y despliegue
    plt.tight_layout()
    print(f"[ÉXITO] Matriz de 4 paneles renderizada correctamente para {len(df)} filas. Desplegando")
    plt.show()

if __name__ == "__main__":
    graficar_cuatro_indices()
