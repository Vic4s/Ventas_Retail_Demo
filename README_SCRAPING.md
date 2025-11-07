# Web Scraping de Ale-Hop.org

Este proyecto extrae información de productos (nombre, descripción, precio) de todas las categorías y subcategorías de la página web ale-hop.org usando Selenium.

## Características

- Extrae productos de todas las categorías y subcategorías automáticamente
- Maneja paginación de forma automática
- Evita detección de bots con configuraciones avanzadas de Selenium
- Exporta datos a CSV con timestamp
- Logging detallado del proceso
- Manejo robusto de errores

## Requisitos Previos

### 1. Instalar Google Chrome o Chromium

El scraper requiere Google Chrome o Chromium instalado en el sistema.

**En Ubuntu/Debian:**
```bash
# Opción 1: Google Chrome
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb
sudo apt-get install -f

# Opción 2: Chromium
sudo apt-get update
sudo apt-get install chromium-browser chromium-chromedriver
```

**En macOS:**
```bash
brew install --cask google-chrome
```

**En Windows:**
Descargar e instalar desde: https://www.google.com/chrome/

### 2. Instalar dependencias de Python

```bash
pip install -r requirements.txt
```

## Estructura del Proyecto

```
Ventas_Retail_Demo/
├── src/
│   ├── scraper_alehop.py      # Script principal de scraping
│   └── soporte.py              # Funciones de soporte para análisis
├── data/
│   └── raw/                    # Aquí se guardan los CSV generados
├── notebooks/
│   └── EDA.ipynb              # Análisis exploratorio de datos
├── requirements.txt            # Dependencias del proyecto
└── README_SCRAPING.md         # Este archivo
```

## Uso

### Ejecución Básica

```bash
python src/scraper_alehop.py
```

El script:
1. Abrirá Chrome en modo headless (sin ventana visible)
2. Navegará a ale-hop.org
3. Extraerá todas las categorías del menú
4. Para cada categoría, extraerá todos los productos
5. Guardará los resultados en `data/raw/productos_alehop_TIMESTAMP.csv`

### Ejecución con Modo Visual (para debugging)

Modifica la línea en `scraper_alehop.py`:

```python
# Cambiar de:
scraper = AleHopScraper(headless=True)

# A:
scraper = AleHopScraper(headless=False)
```

### Uso Programático

```python
from src.scraper_alehop import AleHopScraper

# Crear scraper
scraper = AleHopScraper(headless=True)

# Ejecutar scraping
df_productos = scraper.scrape_all()

# Guardar resultados
scraper.guardar_csv(df_productos, nombre_archivo='mis_productos.csv')

# Ver datos
print(df_productos.head())
```

## Datos Extraídos

El CSV generado contiene las siguientes columnas:

| Columna | Descripción |
|---------|-------------|
| `categoria` | Nombre de la categoría/subcategoría |
| `nombre` | Nombre del producto |
| `descripcion` | Descripción del producto (si está disponible) |
| `precio` | Precio del producto |
| `url` | URL del producto |
| `fecha_extraccion` | Timestamp de cuándo se extrajo el dato |

## Configuración Avanzada

### Modificar Delays

Para evitar sobrecargar el servidor, el scraper incluye delays. Puedes modificarlos en `scraper_alehop.py`:

```python
# Delay después de cargar página
time.sleep(3)  # Línea ~150

# Delay entre categorías
time.sleep(3)  # Línea ~550

# Delay para scroll
time.sleep(2)  # Línea ~240
```

### User Agent

El scraper usa un User Agent de Chrome moderno. Puedes cambiarlo en la función `iniciar_driver()`:

```python
chrome_options.add_argument("--user-agent=TU_USER_AGENT_AQUI")
```

## Solución de Problemas

### Error: "cannot find Chrome binary"

**Solución:** Instala Google Chrome o Chromium (ver sección de Requisitos Previos)

### Error: TimeoutException

**Solución:**
- El sitio web puede estar caído o lento
- Aumenta los timeouts en `esperar_elemento()`:
  ```python
  def esperar_elemento(self, by, value, timeout=20):  # Aumentado de 10 a 20
  ```

### No se extraen productos

**Solución:**
- La estructura HTML del sitio puede haber cambiado
- Activa modo visual (`headless=False`) para ver qué está pasando
- Revisa los selectores CSS en las funciones `extraer_productos_pagina()` y `extraer_info_producto()`

### Error 403 Forbidden

**Solución:**
- El sitio detectó el bot
- Aumenta los delays entre requests
- Modifica el User Agent
- Usa proxies (requiere configuración adicional)

## Análisis de Datos

Una vez extraídos los datos, puedes analizarlos usando pandas:

```python
import pandas as pd

# Cargar CSV
df = pd.read_csv('data/raw/productos_alehop_20250107_123456.csv')

# Ver resumen
print(df.info())
print(df.describe())

# Productos por categoría
print(df['categoria'].value_counts())

# Productos sin precio
print(df[df['precio'] == ''])

# Productos más caros (después de limpiar precios)
df['precio_numerico'] = df['precio'].str.extract(r'(\d+[.,]\d+)')[0].str.replace(',', '.').astype(float)
print(df.nlargest(10, 'precio_numerico')[['nombre', 'precio', 'categoria']])
```

## Notas Importantes

1. **Respeto al sitio web:** El scraper incluye delays para no sobrecargar el servidor. No reduzcas estos delays excesivamente.

2. **Términos de servicio:** Asegúrate de revisar y cumplir con los términos de servicio de ale-hop.org antes de hacer scraping.

3. **Cambios en la web:** Si la estructura HTML del sitio cambia, el scraper puede dejar de funcionar y necesitar actualizaciones.

4. **Privacidad de datos:** Los datos extraídos son públicos, pero úsalos responsablemente.

## Mejoras Futuras

- [ ] Agregar soporte para proxies rotativos
- [ ] Implementar caché para evitar re-scraping
- [ ] Agregar detección automática de cambios en estructura HTML
- [ ] Paralelizar extracción de categorías
- [ ] Agregar más metadatos (imágenes, stock, ratings)
- [ ] Implementar base de datos para almacenamiento
- [ ] Crear dashboard de visualización de datos

## Licencia

Este proyecto es de uso educativo y de demostración.

## Contacto

Para preguntas o sugerencias sobre el proyecto, por favor abre un issue.
