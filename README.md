# Ventas Retail Demo - Proyecto de Web Scraping y Análisis

Proyecto de web scraping y análisis de datos de productos retail de ale-hop.org.

## 🚀 Características

- **Web Scraping con Selenium**: Extracción automatizada de productos de todas las categorías
- **Análisis de Datos**: Herramientas para análisis exploratorio y limpieza de datos
- **Exportación a CSV**: Datos estructurados listos para análisis
- **Notebooks de Ejemplo**: Guías paso a paso para usar el proyecto

## 📋 Contenido del Proyecto

### Scripts de Scraping
- `src/scraper_alehop.py`: Scraper principal usando Selenium
- `src/soporte.py`: Funciones auxiliares para análisis de datos

### Notebooks
- `notebooks/EDA.ipynb`: Análisis exploratorio de datos
- `notebooks/ejemplo_scraping_analisis.ipynb`: Tutorial completo de scraping y análisis

### Datos
- `data/raw/`: Datos extraídos sin procesar
- `data/processed/`: Datos limpios y procesados

## 🛠️ Instalación

### Opción 1: Script Automático (Linux/macOS)
```bash
chmod +x setup.sh
./setup.sh
```

### Opción 2: Manual
```bash
# 1. Instalar dependencias Python
pip install -r requirements.txt

# 2. Instalar Chrome/Chromium
# Ubuntu/Debian:
sudo apt-get install chromium-browser

# macOS:
brew install --cask google-chrome
```

## 📖 Uso Rápido

### Ejecutar el Scraper
```bash
python src/scraper_alehop.py
```

Los datos se guardarán automáticamente en `data/raw/productos_alehop_TIMESTAMP.csv`

### Desde Python/Jupyter
```python
from src.scraper_alehop import AleHopScraper

# Crear scraper y ejecutar
scraper = AleHopScraper(headless=True)
df = scraper.scrape_all()
scraper.guardar_csv(df)
```

## 📊 Datos Extraídos

Cada producto incluye:
- **Categoría**: Categoría/subcategoría del producto
- **Nombre**: Nombre del producto
- **Descripción**: Descripción detallada (si está disponible)
- **Precio**: Precio del producto
- **URL**: Enlace al producto
- **Fecha de extracción**: Timestamp de cuando se extrajo

## 📚 Documentación

Para documentación detallada, ver:
- [README_SCRAPING.md](README_SCRAPING.md) - Guía completa del scraper
- [notebooks/ejemplo_scraping_analisis.ipynb](notebooks/ejemplo_scraping_analisis.ipynb) - Tutorial interactivo

## ⚙️ Requisitos

- Python 3.11+
- Google Chrome o Chromium
- Conexión a Internet

## 🤝 Contribuir

Este es un proyecto de demostración educativa. Siéntete libre de usarlo y modificarlo.

## ⚠️ Aviso Legal

Este proyecto es solo para fines educativos y de demostración. Asegúrate de respetar los términos de servicio del sitio web objetivo y las leyes aplicables sobre web scraping.

## 📝 Licencia

Proyecto de uso educativo
