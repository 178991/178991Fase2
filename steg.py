#!/usr/bin/env python3
from PIL import Image
import sys
import os

#Separador que indica el fin del mensaje oculto
SEPARADOR = "###FIN###"


def texto_a_bits(texto):
    """Convierte un texto en una cadena de bits."""
    bits = ""
    for caracter in texto:
        # Cada carácter se convierte a 8 bits (binario)
        bits += format(ord(caracter), "08b")
    return bits


def bits_a_texto(bits):
    """Convierte una cadena de bits de vuelta a texto."""
    texto = ""
    # Leemos de 8 en 8 bits (1 byte = 1 carácter)
    for i in range(0, len(bits), 8):
        byte = bits[i:i+8]
        if len(byte) == 8:
            texto += chr(int(byte, 2))
    return texto


def encriptar(ruta_imagen, mensaje, ruta_salida):
    """Oculta un mensaje dentro de una imagen usando LSB."""

    # Agregar separador al final del mensaje
    mensaje_completo = mensaje + SEPARADOR
    bits = texto_a_bits(mensaje_completo)

    imagen = Image.open(ruta_imagen)
    imagen = imagen.convert("RGB")  # Asegurar formato RGB
    pixeles = list(imagen.getdata())

    # Verificar que el mensaje cabe en la imagen
    max_bits = len(pixeles) * 3  # 3 canales por pixel (R, G, B)
    if len(bits) > max_bits:
        print(f"El mensaje es muy largo. Máximo {max_bits // 8} caracteres para esta imagen.")
        return False

    nuevos_pixeles = []
    bit_index = 0

    for pixel in pixeles:
        r, g, b = pixel
        canales = [r, g, b]
        nuevos_canales = []

        for canal in canales:
            if bit_index < len(bits):
                # Reemplazar el último bit del canal con el bit del mensaje
                # Ejemplo: 10110011 & 11111110 = 10110010 (limpia último bit)
                #          10110010 | 1         = 10110011 (pone el bit del mensaje)
                nuevo_canal = (canal & 0b11111110) | int(bits[bit_index])
                nuevos_canales.append(nuevo_canal)
                bit_index += 1
            else:
                nuevos_canales.append(canal)

        nuevos_pixeles.append(tuple(nuevos_canales))

    # Guardar la imagen con el mensaje oculto
    imagen_nueva = Image.new("RGB", imagen.size)
    imagen_nueva.putdata(nuevos_pixeles)
    imagen_nueva.save(ruta_salida)

    print(f"\n[OK] Mensaje oculto exitosamente en: {ruta_salida}")
    print(f"     Caracteres ocultos : {len(mensaje)}")
    print(f"     Bits usados        : {len(bits)} de {max_bits} disponibles")
    return True


def desencriptar(ruta_imagen):
    """Extrae el mensaje oculto de una imagen."""

    imagen = Image.open(ruta_imagen)
    imagen = imagen.convert("RGB")
    pixeles = list(imagen.getdata())

    bits = ""
    for pixel in pixeles:
        for canal in pixel:
            # Extraer el último bit de cada canal
            bits += str(canal & 1)

    # Convertir bits a texto
    texto = bits_a_texto(bits)

    # Buscar el separador para saber dónde termina el mensaje
    if SEPARADOR in texto:
        mensaje = texto[:texto.index(SEPARADOR)]
        print(f"\nMensaje extraído exitosamente:")
        print(f"─────────────────────────────────")
        print(f"  {mensaje}")
        print(f"─────────────────────────────────")
        return mensaje
    else:
        print("\nNo se encontró ningún mensaje oculto en esta imagen.")
        return None


def menu():
    """Menú principal de la herramienta."""

    print("\n╔════════════════════════════════════════╗")
    print("║    Ocultar Mensajes con LSB            ║")
    print("║          178991 - 177886               ║")
    print("╚════════════════════════════════════════╝")
    print("\n  1. Ocultar en una imagen un mensaje oculto")
    print("  2. Extraer mensaje oculto de imagen")
    print("  3. Salir")
    print()

    opcion = input("Elige una opción: ").strip()

    if opcion == "1":
        print("\n── OCULTAR MENSAJE ──")
        ruta_imagen = input("Ruta de la imagen original (ej: foto.png): ").strip()

        if not os.path.exists(ruta_imagen):
            print(f"No se encontró el archivo: {ruta_imagen}")
            return

        mensaje = input("Escribe el mensaje a ocultar: ").strip()
        if not mensaje:
            print("El mensaje no puede estar vacío.")
            return

        ruta_salida = input("Nombre para la imagen de salida (ej: foto2.png): ").strip()
        if not ruta_salida:
            ruta_salida = "imagen_oculta.png"

        encriptar(ruta_imagen, mensaje, ruta_salida)

    elif opcion == "2":
        print("\n── EXTRAER MENSAJE ──")
        ruta_imagen = input("Ruta de la imagen con mensaje oculto: ").strip()

        if not os.path.exists(ruta_imagen):
            print(f"No se encontró el archivo: {ruta_imagen}")
            return

        desencriptar(ruta_imagen)

    elif opcion == "3":
        print("\nHasta luego!")
        sys.exit(0)

    else:
        print("\nOpción no válida.")


if __name__ == "__main__":
    # Verificar que Pillow está instalado
    try:
        from PIL import Image
    except ImportError:
        print("Falta instalar Pillow. Ejecuta:")
        print("pip install Pillow")
        sys.exit(1)

    while True:
        menu()
        print()
        continuar = input("¿Deseas realizar otra operación? (s/n): ").strip().lower()
        if continuar != "s":
            print("\nBuen dia! :3")
            break
