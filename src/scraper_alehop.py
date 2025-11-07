"""
Web Scraper para ale-hop.org
Extrae información de productos (nombre, descripción, precio) de todas las categorías y subcategorías.
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager
import logging
from datetime import datetime
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AleHopScraper:
    """Scraper para extraer productos de ale-hop.org"""

    def __init__(self, headless=True):
        """
        Inicializa el scraper con configuración de Selenium.

        Args:
            headless (bool): Si True, ejecuta Chrome en modo headless (sin interfaz gráfica)
        """
        self.base_url = "https://www.ale-hop.org/es"
        self.productos = []
        self.driver = None
        self.headless = headless

    def iniciar_driver(self):
        """Configura e inicia el WebDriver de Chrome"""
        logger.info("Iniciando WebDriver de Chrome...")

        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_argument("--window-size=1920,1080")

        # Configurar opciones adicionales para evitar detección
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

        # Eliminar propiedades de webdriver
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        logger.info("WebDriver iniciado correctamente")

    def cerrar_driver(self):
        """Cierra el WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver cerrado")

    def esperar_elemento(self, by, value, timeout=10):
        """
        Espera a que un elemento esté presente en la página.

        Args:
            by: Tipo de selector (By.CSS_SELECTOR, By.XPATH, etc.)
            value: Valor del selector
            timeout: Tiempo máximo de espera en segundos

        Returns:
            WebElement o None si no se encuentra
        """
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            logger.warning(f"Timeout esperando elemento: {value}")
            return None

    def aceptar_cookies(self):
        """Intenta aceptar el banner de cookies si aparece"""
        try:
            # Intentar varios selectores comunes para botones de cookies
            selectores_cookies = [
                "button[id*='cookie']",
                "button[class*='cookie']",
                "button[id*='accept']",
                "a[id*='cookie']",
                ".cookie-accept",
                "#onetrust-accept-btn-handler",
                ".js-cookie-accept"
            ]

            for selector in selectores_cookies:
                try:
                    boton = WebDriverWait(self.driver, 3).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    boton.click()
                    logger.info("Banner de cookies aceptado")
                    time.sleep(1)
                    return
                except:
                    continue

        except Exception as e:
            logger.debug(f"No se encontró banner de cookies o ya fue aceptado: {e}")

    def extraer_categorias(self):
        """
        Extrae todas las categorías y subcategorías del menú de navegación.

        Returns:
            list: Lista de diccionarios con {nombre, url, es_subcategoria, categoria_padre}
        """
        logger.info("Extrayendo categorías del menú...")
        categorias = []

        try:
            # Navegar a la página principal
            self.driver.get(self.base_url)
            time.sleep(3)

            # Aceptar cookies si aparecen
            self.aceptar_cookies()

            # Intentar diferentes selectores para el menú de navegación
            selectores_menu = [
                "nav a[href*='/es/']",
                ".navigation a",
                ".menu a",
                "header a[href*='/es/']",
                ".nav-item a"
            ]

            enlaces_encontrados = []
            for selector in selectores_menu:
                try:
                    enlaces = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if enlaces:
                        enlaces_encontrados = enlaces
                        logger.info(f"Encontrados {len(enlaces)} enlaces con selector: {selector}")
                        break
                except:
                    continue

            if not enlaces_encontrados:
                logger.error("No se encontraron enlaces de categorías")
                return categorias

            # Filtrar y extraer información de categorías
            for enlace in enlaces_encontrados:
                try:
                    href = enlace.get_attribute('href')
                    texto = enlace.text.strip()

                    # Filtrar enlaces válidos de categorías/productos
                    if (href and texto and
                        '/es/' in href and
                        href.startswith('https://www.ale-hop.org/es/') and
                        texto.lower() not in ['', 'inicio', 'home', 'buscar', 'search', 'carrito', 'cart', 'cuenta', 'account']):

                        categoria = {
                            'nombre': texto,
                            'url': href,
                            'es_subcategoria': False,
                            'categoria_padre': None
                        }

                        # Evitar duplicados
                        if categoria not in categorias:
                            categorias.append(categoria)

                except Exception as e:
                    logger.debug(f"Error procesando enlace: {e}")
                    continue

            logger.info(f"Total de categorías encontradas: {len(categorias)}")

            # Mostrar categorías encontradas
            for cat in categorias:
                logger.info(f"  - {cat['nombre']}: {cat['url']}")

        except Exception as e:
            logger.error(f"Error extrayendo categorías: {e}")

        return categorias

    def extraer_productos_pagina(self, url_categoria, nombre_categoria):
        """
        Extrae productos de una página de categoría, manejando paginación.

        Args:
            url_categoria (str): URL de la categoría
            nombre_categoria (str): Nombre de la categoría

        Returns:
            list: Lista de diccionarios con información de productos
        """
        logger.info(f"Extrayendo productos de: {nombre_categoria}")
        productos_categoria = []
        pagina = 1

        try:
            self.driver.get(url_categoria)
            time.sleep(3)

            while True:
                logger.info(f"  Procesando página {pagina} de {nombre_categoria}")

                # Scroll para cargar productos lazy-load
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

                # Intentar diferentes selectores para productos
                selectores_productos = [
                    ".product-item",
                    ".product-card",
                    ".product",
                    "[class*='product']",
                    ".item-product",
                    "article.product"
                ]

                productos_elementos = []
                for selector in selectores_productos:
                    try:
                        productos_elementos = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if len(productos_elementos) > 0:
                            logger.info(f"    Encontrados {len(productos_elementos)} productos con selector: {selector}")
                            break
                    except:
                        continue

                if not productos_elementos:
                    logger.warning(f"    No se encontraron productos en {nombre_categoria} (página {pagina})")
                    break

                # Extraer información de cada producto
                for idx, producto_elem in enumerate(productos_elementos, 1):
                    try:
                        producto_info = self.extraer_info_producto(producto_elem, nombre_categoria)
                        if producto_info:
                            productos_categoria.append(producto_info)
                            logger.debug(f"    Producto {idx}/{len(productos_elementos)}: {producto_info['nombre']}")
                    except Exception as e:
                        logger.debug(f"    Error extrayendo producto {idx}: {e}")
                        continue

                # Buscar botón de siguiente página
                if not self.ir_siguiente_pagina():
                    logger.info(f"  No hay más páginas en {nombre_categoria}")
                    break

                pagina += 1
                time.sleep(2)

        except Exception as e:
            logger.error(f"Error extrayendo productos de {nombre_categoria}: {e}")

        logger.info(f"Total productos extraídos de {nombre_categoria}: {len(productos_categoria)}")
        return productos_categoria

    def extraer_info_producto(self, producto_elem, categoria):
        """
        Extrae nombre, descripción y precio de un elemento producto.

        Args:
            producto_elem: WebElement del producto
            categoria (str): Nombre de la categoría

        Returns:
            dict: Información del producto o None si hay error
        """
        try:
            # Extraer nombre
            nombre = None
            selectores_nombre = [
                ".product-name",
                ".product-title",
                "h2",
                "h3",
                "[class*='title']",
                "[class*='name']",
                "a.product-link"
            ]

            for selector in selectores_nombre:
                try:
                    elem_nombre = producto_elem.find_element(By.CSS_SELECTOR, selector)
                    nombre = elem_nombre.text.strip()
                    if nombre:
                        break
                except:
                    continue

            # Extraer precio
            precio = None
            selectores_precio = [
                ".price",
                "[class*='price']",
                ".product-price",
                "span.price",
                ".price-final"
            ]

            for selector in selectores_precio:
                try:
                    elem_precio = producto_elem.find_element(By.CSS_SELECTOR, selector)
                    precio = elem_precio.text.strip()
                    if precio:
                        break
                except:
                    continue

            # Extraer descripción
            descripcion = None
            selectores_descripcion = [
                ".product-description",
                ".description",
                "[class*='description']",
                "p"
            ]

            for selector in selectores_descripcion:
                try:
                    elem_desc = producto_elem.find_element(By.CSS_SELECTOR, selector)
                    descripcion = elem_desc.text.strip()
                    if descripcion:
                        break
                except:
                    continue

            # Extraer URL del producto
            url_producto = None
            try:
                link_elem = producto_elem.find_element(By.CSS_SELECTOR, "a")
                url_producto = link_elem.get_attribute('href')
            except:
                pass

            # Solo devolver si al menos tenemos nombre
            if nombre:
                return {
                    'categoria': categoria,
                    'nombre': nombre,
                    'descripcion': descripcion if descripcion else '',
                    'precio': precio if precio else '',
                    'url': url_producto if url_producto else '',
                    'fecha_extraccion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }

        except Exception as e:
            logger.debug(f"Error extrayendo info de producto: {e}")

        return None

    def ir_siguiente_pagina(self):
        """
        Intenta navegar a la siguiente página de productos.

        Returns:
            bool: True si se pudo ir a la siguiente página, False si no
        """
        try:
            selectores_siguiente = [
                "a.next",
                ".pagination a.next",
                "a[rel='next']",
                ".next-page",
                "[class*='next']",
                ".pagination .next",
                "a[aria-label*='Next']",
                "a[aria-label*='Siguiente']"
            ]

            for selector in selectores_siguiente:
                try:
                    boton_siguiente = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if boton_siguiente.is_displayed() and boton_siguiente.is_enabled():
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", boton_siguiente)
                        time.sleep(1)
                        boton_siguiente.click()
                        time.sleep(2)
                        return True
                except:
                    continue

        except Exception as e:
            logger.debug(f"No se pudo ir a siguiente página: {e}")

        return False

    def scrape_all(self):
        """
        Ejecuta el scraping completo de todas las categorías y productos.

        Returns:
            pd.DataFrame: DataFrame con todos los productos
        """
        logger.info("="*80)
        logger.info("INICIANDO SCRAPING DE ALE-HOP.ORG")
        logger.info("="*80)

        try:
            # Iniciar driver
            self.iniciar_driver()

            # Extraer categorías
            categorias = self.extraer_categorias()

            if not categorias:
                logger.error("No se encontraron categorías. Abortando scraping.")
                return pd.DataFrame()

            # Extraer productos de cada categoría
            for idx, categoria in enumerate(categorias, 1):
                logger.info(f"\n[{idx}/{len(categorias)}] Procesando categoría: {categoria['nombre']}")

                productos_cat = self.extraer_productos_pagina(
                    categoria['url'],
                    categoria['nombre']
                )

                self.productos.extend(productos_cat)

                # Pausa entre categorías para no sobrecargar el servidor
                if idx < len(categorias):
                    time.sleep(3)

            logger.info("="*80)
            logger.info(f"SCRAPING COMPLETADO - Total productos: {len(self.productos)}")
            logger.info("="*80)

            # Convertir a DataFrame
            df = pd.DataFrame(self.productos)

            return df

        except Exception as e:
            logger.error(f"Error en scraping: {e}")
            return pd.DataFrame()

        finally:
            self.cerrar_driver()

    def guardar_csv(self, df, nombre_archivo=None):
        """
        Guarda el DataFrame en un archivo CSV.

        Args:
            df (pd.DataFrame): DataFrame con los productos
            nombre_archivo (str): Nombre del archivo (opcional)
        """
        if df.empty:
            logger.warning("No hay datos para guardar")
            return

        # Crear directorio de salida si no existe
        output_dir = Path(__file__).parent.parent / 'data' / 'raw'
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generar nombre de archivo si no se proporciona
        if nombre_archivo is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            nombre_archivo = f'productos_alehop_{timestamp}.csv'

        # Asegurar extensión .csv
        if not nombre_archivo.endswith('.csv'):
            nombre_archivo += '.csv'

        ruta_completa = output_dir / nombre_archivo

        # Guardar CSV
        df.to_csv(ruta_completa, index=False, encoding='utf-8-sig')

        logger.info(f"\n{'='*80}")
        logger.info(f"DATOS GUARDADOS EXITOSAMENTE")
        logger.info(f"{'='*80}")
        logger.info(f"Archivo: {ruta_completa}")
        logger.info(f"Registros: {len(df)}")
        logger.info(f"Columnas: {list(df.columns)}")
        logger.info(f"{'='*80}\n")


def main():
    """Función principal para ejecutar el scraper"""

    # Crear instancia del scraper
    scraper = AleHopScraper(headless=True)

    # Ejecutar scraping
    df_productos = scraper.scrape_all()

    # Guardar resultados
    if not df_productos.empty:
        scraper.guardar_csv(df_productos)

        # Mostrar resumen
        print("\n" + "="*80)
        print("RESUMEN DE DATOS EXTRAÍDOS")
        print("="*80)
        print(f"\nTotal de productos: {len(df_productos)}")
        print(f"\nPrimeros 5 productos:")
        print(df_productos.head())
        print(f"\nCategorías encontradas: {df_productos['categoria'].nunique()}")
        print(df_productos['categoria'].value_counts())
    else:
        logger.error("No se extrajeron datos")


if __name__ == "__main__":
    main()
