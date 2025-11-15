## Analizador Sintáctico – AST, Tabla de Símbolos y Código de Tres Direcciones

un analizador muy simplificado para una mini-gramática de Python.
Permite procesar una sola línea de codigo, generar su AST, extraer la tabla de simbolos y producir codigo de tres direcciones

## funcionamiento del programa

Lee una sola línea desde entrada:

- ejemplo:

      x = y - 5 * z

Construye un AST:
 - ejemplo:

        x =
          -
            Id(y)
            *
              Num(5)
              Id(z)

Construye la tabla de símbolos:

- ejemplo:

      - x
      - y
      - z

Genera código de tres direcciones:

- ejemplo:

      t1 = 5 * z
      t2 = y - t1
      x = t2

## Estructura del codigo

El programa está dividido en componentes:

# Lexer

Convierte la cadena en tokens:

    ID, NUM, +, -, *, /, =, print, (, ).

# Parser

Implementa un analizador descendente recursivo basado en la gramática

# AST Nodes

Clases para:

- Assign

- Print

- BinOp

- Num

- Var

# TableBuilder

Recorre el AST y extrae los identificadores.

# ThreeAddressCodeGenerator

Genera instrucciones como:

    t1 = ...
    t2 = ...

## Ejecucion

Ejecuta el programa:

    python3 tabla.py

Luego ingresas un sentencia de una linea, como:

    a = b + c * 2
