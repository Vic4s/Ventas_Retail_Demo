import pandas as pd
import numpy as np
from IPython.display import display
from pathlib import Path
import unicodedata


    
def cargar_df_list_desde_directorio_csv(dir_path, patron="*.csv", imprimir_info=True, devolver_detalle=False):
    """
    Busca CSVs en un directorio, intenta leer cada archivo con cargar_todos_csv
    y devuelve una lista de DataFrames.

    Args:
        dir_path (str | Path): Directorio donde buscar CSVs.
        patron (str): Patrón de búsqueda (por defecto "*.csv").
        imprimir_info (bool): Si True, imprime resumen de archivos encontrados.
        devolver_detalle (bool): Si True, devuelve también rutas, encodings y separadores.

    Returns:
        list[pd.DataFrame] | tuple: 
            - Si devolver_detalle=False: lista de DataFrames
            - Si devolver_detalle=True: (df_list, paths, encodings, separadores)
    """
    base = Path(dir_path)
    csv_paths = list(base.glob(patron))

    if imprimir_info:
        print(f"[INFO] Encontrados {len(csv_paths)} CSV:")
        for p in csv_paths:
            print("   -", p.name)

    if not csv_paths:
        raise FileNotFoundError(
            f"No se encontraron CSV en {base.resolve()} con patrón '{patron}'. ¿Ruta correcta?"
        )

    df_list = []
    paths = []
    encs = []
    seps = []

    for path in csv_paths:
        df, enc, sep = cargar_todos_csv(path)
        df_list.append(df)
        paths.append(path)
        encs.append(enc)
        seps.append(sep)

    if devolver_detalle:
        return df_list, paths, encs, seps

    return df_list



def cargar_todos_csv(path):
    """
    Intenta leer un CSV probando varios separadores y encodings.
    Devuelve (df, encoding, sep). Lanza ValueError si no puede leer.
    """

    archivo = []

    for enc in ("utf-8-sig", "utf-8", "latin-1", "utf-16"):

        for sep in (",", ";", "|", "\t"):

            try:
                df = pd.read_csv(path, encoding=enc, sep=sep)
                
                if df.shape[1] > 1: # al menos 2 columnas
                    print(f"[OK] {path.name}: encoding={enc}, sep='{sep}', shape={df.shape}")
                    return df, enc, sep 
                else:
                    archivo.append((enc, sep, "solo 1 columna"))
            except Exception as e:
                archivo.append((enc, sep, str(e)))

    # En caso de error, mostrar intentos
    print(f"[ERROR] No pude leer {path.name}. Intentos:")

    for enc, sep, err in archivo[:10]:  # mostrar algunos intentos
        print(f"   enc={enc}, sep='{sep}' -> {err}")

    raise ValueError(f"No se pudo leer {path}")




def normalizar_nombres_columnas(name: str) -> str:
    """
    Normaliza el nombre de una columna.

    Parámetros:
    - name: str, nombre original de la columna

    Retorna:
    - str, nombre normalizado
    1. Elimina espacios al inicio y fin.
    2. Convierte a minúsculas.
    3. Reemplaza espacios por guiones bajos.
    4. Reemplaza '%' por 'pct'.
    5. Reemplaza '-' por '_'.
    
    Devuelve el nombre normalizado.    
    """
    name = name.strip()
    name = name.lower()
    name = name.replace(" ", "_")
    name = name.replace("%", "pct")
    name = name.replace("-", "_")
    return name


def normalizar_columnas_df_list(df_list, mostrar_cambios=True):
    """
    Normaliza los nombres de columnas de cada DataFrame en df_list usando normalizar_nombres_columnas().

    Parámetros:
    - df_list: lista de pandas.DataFrame
    - mostrar_cambios: si True, imprime las columnas antes/después y los cambios detectados

    Retorna:
    - lista de DataFrames con columnas normalizadas
    """
    df_list_norm = []  # lista de dataframes normalizados

    for i, df in enumerate(df_list):
        old_cols = list(df.columns)
        d2 = df.rename(columns=lambda c: normalizar_nombres_columnas(str(c)))
        new_cols = list(d2.columns)

        if mostrar_cambios and old_cols != new_cols:
            print(f"[INFO] Normalizadas columnas en DF {i}:")
            cambios = list(zip(old_cols, new_cols))
            for old, new in cambios:
                if old != new:
                    print(f"   -   '{old}' -> '{new}'")

        df_list_norm.append(d2)

    return df_list_norm



def describe_frecuencia_categoricas(df):
    """
    Calcula un resumen de frecuencia para variables categóricas en un DataFrame.

    Args:
        df: DataFrame con variables categóricas

    Returns:
        DataFrame con resumen de frecuencia de variables categóricas
    """
    df_categoricas = df.select_dtypes(include='object')

    count = df_categoricas.count()
    unique = df_categoricas.nunique()
    top = df_categoricas.mode().iloc[0]
    freq = df_categoricas.apply(lambda x: x.value_counts().max())
    
    resumen = pd.DataFrame({
        'count' : count,
        'unique': unique,
        'top': top,
        'freq': freq,
        '%_frecuencia': (freq / count) * 100
    })
    
    return resumen



def resumen_valores_columna(df, columna):
    """
    Devuelve un resumen con los valores únicos y el porcentaje de cada valor (incluyendo nulos) de una columna.

    Parámetros:
    - df: DataFrame de entrada
    - columna: nombre de la columna a analizar (str)

    Retorna:
    - Un DataFrame con columnas: 'Cantidad' y '%'
    """
    total = df[columna].shape[0]

    cont = df[columna].value_counts(dropna=False).reset_index()
    cont.columns = [columna, 'Cantidad']
    cont['%'] = round((cont['Cantidad'] / total) * 100, 2)

    return cont


def mostrar_todos_valores_columna(df, columna, max_filas=None):
    """
    Muestra por pantalla el resumen de valores únicos de una columna
    usando una función resumen, mostrando todas (o n) filas en pantalla.

    Parámetros:
    - df: DataFrame de entrada.
    - columna: str, nombre de la columna a resumir.
    - funcion_resumen: función que recibe (df, columna) y devuelve un DataFrame resumen.
    - max_filas: int o None, máximo de filas a mostrar (None para mostrar todas).

    Ejemplo de uso:
        mostrar_resumen_columna(df, 'Cliente')
        mostrar_resumen_columna(df_2, "Cliente", max_filas=50)
    """
    if max_filas is None:
        with pd.option_context('display.max_rows', None):
            display(resumen_valores_columna(df, columna))
    else:
        with pd.option_context('display.max_rows', max_filas):
            display(resumen_valores_columna(df, columna))



def nulos_df (df, ordenar_desc=False):
    """ 
    Devuelve un Dataframe con las columnas y el porcentaje de nulos de cada columna.
    """

    df_nulos = pd.DataFrame({
        'Nulos': df.isnull().sum(),
        '% Nulos': round(((df.isnull().sum() / len(df) ) *100),2)
    })

    if ordenar_desc:
        df_nulos = df_nulos.sort_values('Nulos', ascending=False)

    return df_nulos



def resumen_df(df):
    """
    Devuelve un DataFrame con un resumen completo de cada columna del DataFrame dado.
    
    Muestra para cada columna:
    - Tipo de dato
    - Total de valores
    - Valores únicos
    - Porcentaje de nulos
    - Cantidad de valores duplicados
    
    Args:
        df (pd.DataFrame): DataFrame de entrada
        
    Returns:
        pd.DataFrame: DataFrame con el resumen de cada columna
    """
    return pd.DataFrame({
        'Columna': df.columns,
        'Tipo': [str(df[col].dtype) for col in df.columns],
        'Total_Valores': [len(df[col]) for col in df.columns],
        'Valores_Unicos': [df[col].nunique() for col in df.columns],
        '%_Nulos': [round((df[col].isnull().sum() / len(df)) * 100, 2) 
                    for col in df.columns],
        'Duplicados': [df[col].duplicated().sum() for col in df.columns]
    })



def convertir_columnas_datetime(df, columnas, formato="%d/%m/%Y"):
    """
    Convierte columnas a tipo datetime con control de errores.

    Args:
        df (pd.DataFrame): DataFrame con los datos.
        columnas (list): Lista de nombres de columnas a convertir.
        formato (str): Formato esperado. Por defecto: "%d/%m/%Y".

    Returns:
        pd.DataFrame: DataFrame con columnas convertidas a datetime.
    """
    for col in columnas:
        try:
            df[col] = pd.to_datetime(df[col], format=formato, errors='coerce')

            errores = df[col].isna().sum()
            convertidos = df[col].notna().sum()

            total = len(df[col])
            porcentaje_convertidos = round((convertidos / total) * 100, 2)
            print(f"En '{col}' hay {convertidos} valores convertidos ({porcentaje_convertidos}%).")

            porcentaje_errores = round((errores / total) * 100, 2)
            print(f"En '{col}' hay {errores} valores no convertidos ({porcentaje_errores}%).")

        except Exception as e:
            print(f"Error al convertir la columna '{col}': {e}")


def convertir_columna_bool(df, columna):
    """
    Reemplaza en df[columna] los valores 'si'/'sí' por True y 'no' por False,
    y convierte toda la columna al tipo booleano.

    Args:
      df      : DataFrame sobre el que trabajamos (modifica in-place).
      columna : nombre de la columna a convertir.

    Returns:
      None (modifica df directamente).
    """

    # Comprobar que la columna existe
    if columna not in df.columns:
        print(f"La columna '{columna}' no existe en el DataFrame.")
        return

    # Normalizar a minúsculas y quitar espacios al inicio y fin
    df[columna] = df[columna].astype(str).str.strip().str.lower()

    # Mapear los valores a booleanos
    df[columna] = df[columna].map({
        'si': True,
        'sí': True,
        'no': False
    })

    # Convertir el tipo de la columna a bool
    df[columna] = df[columna].astype('boolean') # usamos .astype('boolean') en vez de .astype(bool) porque .astype('boolean') permite mantener los nulos (con <NA>) sin convertilos a False automáticamente  

    print(f"Columna '{columna}' convertida a booleano.")

    

def limpiar_columna_texto(df, nombre_col, col_no_cambiar=None):
    """
    Limpia y normaliza in-place una columna de texto en un DataFrame,
    y devuelve cuántos valores han sido modificados.

    Transformaciones aplicadas:
      1. Convertir a string.
      2. Eliminar espacios al principio y al final.
      3. Colapsar múltiples espacios internos en uno solo.
      4. Eliminar puntos ".".
      5. Normalizar caracteres Unicode (acentos, eñes…) a ASCII.
      6. Convertir a mayúsculas.

    Parámetros
    ----------
    df : pandas.DataFrame
        DataFrame que contiene la columna a limpiar.
    nombre_col : str
        Nombre de la columna de texto a estandarizar.
    col_no_cambiar : list
        Lista de columnas que no se deben limpiar.

    Retorna
    -------
    int
        Número de celdas cuyo valor ha cambiado tras la limpieza.
    """
    # Verificar que la columna existe
    if nombre_col not in df.columns:
        print(f"[ERROR] La columna '{nombre_col}' no existe en el DataFrame.")
        return 0

    # Si la columna está en la lista de no cambiar, no hacer nada
    if col_no_cambiar and nombre_col in col_no_cambiar:
        print(f"[INFO] Columna '{nombre_col}' en lista de no cambiar. Saltando limpieza.")
        return 0

    # Guardamos copia para comparar después
    valor_original = df[nombre_col].astype(str).copy()

    # Aplicar transformaciones
    valor_modificado = df[nombre_col].astype(str)
    # 1) strip
    valor_modificado = valor_modificado.str.strip()
    # 2) colapsar espacios
    valor_modificado = valor_modificado.str.replace(r'\s+', ' ', regex=True)
    # 3) quitar puntos
    valor_modificado = valor_modificado.str.replace('.', '', regex=False)
    # 4) normalizar Unicode → ASCII
    valor_modificado = valor_modificado.map(lambda s: unicodedata.normalize('NFKD', s))
    valor_modificado = valor_modificado.str.encode('ascii', errors='ignore').str.decode('utf-8')
    # 5) Title
    valor_modificado = valor_modificado.str.title()
    # 6) Capitalizar
    valor_modificado = valor_modificado.str.capitalize()

    # Sobrescribimos en el DataFrame
    df[nombre_col] = valor_modificado

    # Contamos cuántos han cambiado
    diffs = (valor_original != valor_modificado).sum()
    print(f"{diffs} valores actualizados en la columna '{nombre_col}'")
    
    return diffs



def top_sellers_resumen(
    df: pd.DataFrame,
    group_col: str = "sales_rep",
    amount_col: str = "sales_amount",
    category_col: str = "product_category",
    ventas_col_name: str = "ventas_totales",
    as_index: bool = True
) -> pd.DataFrame:
    """
    Devuelve un DataFrame con resumen por vendedor:
      - ventas_totales (suma de amount_col)
      - %_ventas (opcional)
      - uds_vendidas (opcional, conteo de filas por vendedor)
      - ingreso_por_uds (opcional)
      - categoria_mas_vendida (nombre de categoría más frecuente)
    Parámetros:
      df: DataFrame origen
      group_col, amount_col, category_col: nombres de columnas
      as_index: si True devuelve group_col como índice, si False como columna
    """

    ventas_col_name = "ventas_totales"
    
    # 1) Ventas totales por vendedor
    df_ventas_vendedor = (
        df.groupby(group_col)[amount_col]
        .sum()
        .reset_index()
        .set_index(group_col)
        .rename(columns={amount_col: ventas_col_name})
        .sort_values(ventas_col_name, ascending=False)
    )

    # 2) Unidades vendidas por vendedor
    df_ventas_vendedor["uds_vendidas"] = df[group_col].value_counts(dropna=False)

    # 3) Ingreso por unidad vendida
    df_ventas_vendedor["ingreso_por_uds"] = (df_ventas_vendedor[ventas_col_name] / df_ventas_vendedor["uds_vendidas"]).replace([np.inf, -np.inf], np.nan).round(2) # Reemplaza infinitos (negativos y positivos) por NaN

    # 4) % ventas
    total = df_ventas_vendedor[ventas_col_name].sum()
    df_ventas_vendedor["%_ventas"] = ((df_ventas_vendedor[ventas_col_name] / total) * 100).round(2)

    # 5) Categoria más vendida por vendedor
    df_ventas_vendedor_categoria =  df.groupby(group_col)[category_col]
    df_ventas_vendedor['categoria_mas_vendida'] = df_ventas_vendedor_categoria.agg(lambda x: x.value_counts(dropna=False).idxmax())
    # .idxmax() --> cuenta frecuencias de cada valor y obtiene el índice del valor máximo --> Devuelve un único valor y Control sobre NaN con dropna en value_counts()
    
    # df_ventas_vendedor['categoria_mas_vendida'] = df_ventas_vendedor_categoria.agg(lambda x: x.mode())
    # mode() --> Puede devolver múltiples valores si hay empate, no maneja bien los valores nulos y puede causar errores si devuelve una Series vacía
     
    # 6) Importe mínimo y máximo de venta por vendedor
    df_ventas_vendedor_min_max = (
        df.groupby(group_col)[amount_col]
        .agg(['min', 'max'])
        .rename(columns={'min': 'importe_min_venta', 'max': 'importe_max_venta'})
    )

    df_ventas_vendedor["importe_min_venta"] = df_ventas_vendedor_min_max['importe_min_venta']
    df_ventas_vendedor["importe_max_venta"] = df_ventas_vendedor_min_max['importe_max_venta']

    # 7) Promedio mensual de ventas por vendedor
    df_ventas_vendedor_mes = (
        df.groupby([group_col, df['sale_date'].dt.to_period('M')])[amount_col]
        .mean()
        .reset_index()
        .set_index(group_col)
    )

    df_ventas_vendedor['promedio_mensual_ventas'] = df_ventas_vendedor_mes.groupby(group_col)[amount_col].mean().round(2)

    # 8) Ordenar por ventas totales
    df_ventas_vendedor = df_ventas_vendedor.sort_values(ventas_col_name, ascending = False)

    if not as_index: # si True devuelve group_col como índice, si False como columna
        df_ventas_vendedor = df_ventas_vendedor.reset_index()

    return df_ventas_vendedor



# ============================================
# FUNCIONES ESPECÍFICAS PARA ANALYTICS RETAIL
# ============================================

def calcular_kpis_ventas(df, col_fecha, col_cantidad, col_monto):
    """
    Calcula KPIs básicos de ventas: total ventas, unidades, ticket promedio.
    
    Args:
        df: DataFrame con los datos de ventas
        col_fecha: nombre de la columna de fecha
        col_cantidad: nombre de la columna de cantidad vendida
        col_monto: nombre de la columna de monto/amount
        
    Returns:
        dict con los KPIs calculados
    """
    total_ventas = df[col_monto].sum()
    total_unidades = df[col_cantidad].sum()
    ticket_promedio = total_ventas / len(df) if len(df) > 0 else 0
    
    kpis = {
        'total_ventas': total_ventas,
        'total_unidades': total_unidades,
        'ticket_promedio': ticket_promedio,
        'num_ordenes': len(df)
    }
    
    print(f"[KPIs] Total Ventas: {total_ventas:,.2f}")
    print(f"[KPIs] Total Unidades: {total_unidades:,.0f}")
    print(f"[KPIs] Ticket Promedio: {ticket_promedio:,.2f}")
    print(f"[KPIs] Número de Órdenes: {kpis['num_ordenes']:,}")
    
    return kpis


def calcular_tasa_conversion(df, col_status):
    """
    Calcula la tasa de conversión (órdenes completadas vs canceladas).
    
    Args:
        df: DataFrame con órdenes
        col_status: nombre de la columna con el estado de la orden
        
    Returns:
        dict con tasas de conversión
    """
    total = len(df)
    
    # Contar órdenes completadas (asumiendo estados como "Shipped", "Delivered")
    completadas = df[col_status].str.contains('Shipped|Delivered', case=False, na=False).sum()
    canceladas = df[col_status].str.contains('Cancelled', case=False, na=False).sum()
    
    tasa_completadas = (completadas / total * 100) if total > 0 else 0
    tasa_canceladas = (canceladas / total * 100) if total > 0 else 0
    
    print(f"[Conversión] Total Órdenes: {total:,}")
    print(f"[Conversión] Completadas: {completadas:,} ({tasa_completadas:.2f}%)")
    print(f"[Conversión] Canceladas: {canceladas:,} ({tasa_canceladas:.2f}%)")
    
    return {
        'total': total,
        'completadas': completadas,
        'canceladas': canceladas,
        'tasa_completadas_pct': tasa_completadas,
        'tasa_canceladas_pct': tasa_canceladas
    }


def calcular_ventas_por_categoria(df, col_categoria, col_monto):
    """
    Calcula ventas totales por categoría.
    
    Args:
        df: DataFrame con los datos
        col_categoria: nombre de la columna de categoría
        col_monto: nombre de la columna de monto
        
    Returns:
        DataFrame ordenado por ventas descendente
    """
    ventas_cat = df.groupby(col_categoria)[col_monto].agg(['sum', 'count', 'mean']).reset_index()
    ventas_cat.columns = ['categoria', 'ventas_totales', 'num_ordenes', 'ticket_promedio']
    ventas_cat = ventas_cat.sort_values('ventas_totales', ascending=False)
    ventas_cat['porcentaje_ventas'] = (ventas_cat['ventas_totales'] / ventas_cat['ventas_totales'].sum() * 100).round(2)
    
    print("\n[Ventas por Categoría]")
    print(ventas_cat.to_string(index=False))
    
    return ventas_cat


def calcular_ventas_por_estado(df, col_estado, col_monto):
    """
    Calcula ventas totales por estado geográfico.
    
    Args:
        df: DataFrame con los datos
        col_estado: nombre de la columna de estado
        col_monto: nombre de la columna de monto
        
    Returns:
        DataFrame ordenado por ventas descendente
    """
    ventas_estado = df.groupby(col_estado)[col_monto].agg(['sum', 'count']).reset_index()
    ventas_estado.columns = ['estado', 'ventas_totales', 'num_ordenes']
    ventas_estado = ventas_estado.sort_values('ventas_totales', ascending=False)
    ventas_estado['porcentaje_ventas'] = (ventas_estado['ventas_totales'] / ventas_estado['ventas_totales'].sum() * 100).round(2)
    
    print("\n[Top 10 Estados por Ventas]")
    print(ventas_estado.head(10).to_string(index=False))
    
    return ventas_estado


def limpiar_montos(df, col_monto):
    """
    Limpia una columna de montos: elimina caracteres no numéricos y convierte a float.
    
    Args:
        df: DataFrame
        col_monto: nombre de la columna de monto
        
    Returns:
        None (modifica in-place)
    """
    # Convertir a string, eliminar caracteres no numéricos excepto punto y coma
    df[col_monto] = df[col_monto].astype(str).str.replace(r'[^\d.,]', '', regex=True)
    # Reemplazar coma por punto para decimales
    df[col_monto] = df[col_monto].str.replace(',', '.')
    # Convertir a float, los errores se convierten a NaN
    df[col_monto] = pd.to_numeric(df[col_monto], errors='coerce')
    
    valores_validos = df[col_monto].notna().sum()
    valores_nulos = df[col_monto].isna().sum()
    total = len(df)
    
    print(f"[Limpieza Montos] Valores válidos: {valores_validos} ({valores_validos/total*100:.2f}%)")
    print(f"[Limpieza Montos] Valores nulos: {valores_nulos} ({valores_nulos/total*100:.2f}%)")


def crear_columnas_fecha(df, col_fecha):
    """
    Crea columnas derivadas de fecha: año, mes, día, día_semana.
    
    Args:
        df: DataFrame
        col_fecha: nombre de la columna de fecha (datetime)
        
    Returns:
        None (modifica in-place añadiendo columnas)
    """
    if col_fecha not in df.columns:
        print(f"[ERROR] Columna '{col_fecha}' no existe")
        return
    
    df['anio'] = df[col_fecha].dt.year
    df['mes'] = df[col_fecha].dt.month
    df['dia'] = df[col_fecha].dt.day
    df['dia_semana'] = df[col_fecha].dt.day_name()
    
    print(f"[Columnas Fecha] Creadas: anio, mes, dia, dia_semana")


def exportar_dataset_limpio(df, ruta_salida, nombre_archivo):
    """
    Exporta un DataFrame limpio a parquet.
    
    Args:
        df: DataFrame a exportar
        ruta_salida: Path o string con la ruta de destino
        nombre_archivo: nombre del archivo (sin extensión)
        
    Returns:
        None
    """
    ruta_completa = Path(ruta_salida) / f"{nombre_archivo}.parquet"
    
    df.to_parquet(ruta_completa, index=False, engine='pyarrow')
    
    print(f"[Exportación] Dataset exportado a: {ruta_completa}")
    print(f"[Exportación] Shape: {df.shape}")
    print(f"[Exportación] Columnas: {list(df.columns)}")


def generar_reporte_html(titulo, contenido_secciones, ruta_salida, nombre_archivo):
    """
    Genera un reporte HTML con visualizaciones, KPIs e insights.
    
    Args:
        titulo: Título del reporte
        contenido_secciones: dict con {titulo_seccion: contenido_html}
        ruta_salida: Path o string con la ruta de destino
        nombre_archivo: nombre del archivo (sin extensión)
        
    Returns:
        None
    """
    ruta_completa = Path(ruta_salida) / f"{nombre_archivo}.html"
    
    html = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{titulo}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2E86AB;
            border-bottom: 3px solid #2E86AB;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #A23B72;
            margin-top: 30px;
            border-left: 4px solid #A23B72;
            padding-left: 15px;
        }}
        h3 {{
            color: #6A994E;
            margin-top: 20px;
        }}
        .kpi-box {{
            background-color: #f8f9fa;
            border-left: 4px solid #2E86AB;
            padding: 15px;
            margin: 15px 0;
            border-radius: 4px;
        }}
        .insight-box {{
            background-color: #fff3cd;
            border-left: 4px solid #F18F01;
            padding: 15px;
            margin: 15px 0;
            border-radius: 4px;
        }}
        .recomendacion {{
            background-color: #d1ecf1;
            border-left: 4px solid #6A994E;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #2E86AB;
            color: white;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .fecha {{
            color: #6c757d;
            font-size: 0.9em;
            text-align: right;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{titulo}</h1>
        <div class="fecha">Generado: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
"""
    
    for titulo_seccion, contenido in contenido_secciones.items():
        html += f"""
        <h2>{titulo_seccion}</h2>
        <div>{contenido}</div>
"""
    
    html += """
    </div>
</body>
</html>
"""
    
    with open(ruta_completa, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"[Reporte] Reporte HTML generado en: {ruta_completa}")
