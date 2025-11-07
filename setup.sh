#!/bin/bash
# Script de configuración para el proyecto de Web Scraping Ale-Hop

echo "=================================="
echo "Configuración del Proyecto"
echo "=================================="

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Función para imprimir con color
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 1. Verificar Python
print_info "Verificando Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    print_info "Python encontrado: $PYTHON_VERSION"
else
    print_error "Python 3 no está instalado. Por favor instálalo primero."
    exit 1
fi

# 2. Crear entorno virtual (opcional)
read -p "¿Deseas crear un entorno virtual? (s/n): " create_venv
if [[ $create_venv == "s" ]] || [[ $create_venv == "S" ]]; then
    print_info "Creando entorno virtual..."
    python3 -m venv venv
    print_info "Activando entorno virtual..."
    source venv/bin/activate
    print_info "Entorno virtual creado y activado"
else
    print_warning "Saltando creación de entorno virtual"
fi

# 3. Instalar dependencias de Python
print_info "Instalando dependencias de Python..."
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    print_info "Dependencias de Python instaladas correctamente"
else
    print_error "Error instalando dependencias de Python"
    exit 1
fi

# 4. Verificar/Instalar Chrome/Chromium
print_info "Verificando Google Chrome / Chromium..."

if command -v google-chrome &> /dev/null; then
    CHROME_VERSION=$(google-chrome --version)
    print_info "Google Chrome encontrado: $CHROME_VERSION"
elif command -v chromium-browser &> /dev/null; then
    CHROME_VERSION=$(chromium-browser --version)
    print_info "Chromium encontrado: $CHROME_VERSION"
elif command -v chromium &> /dev/null; then
    CHROME_VERSION=$(chromium --version)
    print_info "Chromium encontrado: $CHROME_VERSION"
else
    print_warning "Chrome/Chromium no encontrado"
    echo ""
    echo "Para ejecutar el scraper necesitas instalar Chrome o Chromium:"
    echo ""
    echo "Ubuntu/Debian:"
    echo "  sudo apt-get update"
    echo "  sudo apt-get install chromium-browser"
    echo ""
    echo "macOS:"
    echo "  brew install --cask google-chrome"
    echo ""
    echo "Windows:"
    echo "  Descarga desde: https://www.google.com/chrome/"
    echo ""

    read -p "¿Deseas intentar instalar Chromium ahora? (s/n - solo Linux): " install_chrome
    if [[ $install_chrome == "s" ]] || [[ $install_chrome == "S" ]]; then
        print_info "Intentando instalar Chromium..."

        if [[ "$OSTYPE" == "linux-gnu"* ]]; then
            # Detectar distribución
            if [ -f /etc/debian_version ]; then
                sudo apt-get update
                sudo apt-get install -y chromium-browser chromium-chromedriver
            elif [ -f /etc/redhat-release ]; then
                sudo yum install -y chromium chromedriver
            else
                print_error "Distribución de Linux no soportada automáticamente"
                print_info "Por favor instala Chrome/Chromium manualmente"
            fi
        else
            print_error "Instalación automática solo disponible en Linux"
            print_info "Por favor instala Chrome/Chromium manualmente"
        fi
    fi
fi

# 5. Crear estructura de directorios
print_info "Verificando estructura de directorios..."
mkdir -p data/raw
mkdir -p data/processed
mkdir -p notebooks
mkdir -p src
print_info "Estructura de directorios verificada"

# 6. Verificar permisos
print_info "Configurando permisos..."
chmod +x src/scraper_alehop.py 2>/dev/null || true
print_info "Permisos configurados"

# 7. Resumen
echo ""
echo "=================================="
echo "Configuración Completada"
echo "=================================="
echo ""
print_info "Para ejecutar el scraper:"
echo "  python src/scraper_alehop.py"
echo ""
print_info "Para activar el entorno virtual (si lo creaste):"
echo "  source venv/bin/activate"
echo ""
print_info "Para ver la documentación:"
echo "  cat README_SCRAPING.md"
echo ""

# Si estamos en un entorno virtual, recordar al usuario
if [[ -n "$VIRTUAL_ENV" ]]; then
    print_info "Estás en el entorno virtual: $VIRTUAL_ENV"
fi

print_info "¡Listo para usar!"
