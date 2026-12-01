# Máscara ↔ Wildcard

Conversor de línea de comandos entre **máscara de subred** y **wildcard** (la máscara invertida que usan las ACLs y OSPF en Cisco IOS), con validación de las entradas.

```
$ python3 mascara_wildcard.py -m 255.255.255.252
mascara: 255.255.255.252 ---> wildcard: 0.0.0.3

$ python3 mascara_wildcard.py -w 0.0.0.63
wildcard: 0.0.0.63 ---> mascara: 255.255.255.192
```

## Por qué

En un router Cisco, `access-list 1 permit 192.168.0.0 255.255.0.0` **no** hace lo que parece: la ACL espera una wildcard (`0.0.255.255`), no una máscara. Confundirlas es un error típico de troubleshooting, y esta herramienta hace la conversión y avisa cuando una entrada no es válida.

## Uso

Requiere **Python 3.10+**. Sin dependencias externas.

```
python3 mascara_wildcard.py -m <máscara | /prefijo | prefijo>
python3 mascara_wildcard.py -w <wildcard>
python3 mascara_wildcard.py -m <máscara> -w <wildcard>   # las dos a la vez
```

| Entrada | Salida |
|---|---|
| `-m 255.255.255.0` | wildcard `0.0.0.255` |
| `-m /26` o `-m 26` | wildcard `0.0.0.63` |
| `-w 0.0.0.63` | máscara `255.255.255.192` |
| `-m 255.0.255.0` | `Invalida` (bits no contiguos) |
| `-m 127.255.255.255` | `Invalida` (es una wildcard, no una máscara) |
| `-w 0.0.0.5` | `Invalida` |
| `-m 300.1.1.1` / `-m 255.255.255` | `Invalida` |

## Cómo funciona

**Conversión:** máscara y wildcard son complementarias octeto a octeto, así que cada una sale de la otra con `255 − octeto`.

**Validación de la máscara:** se apoya en el módulo `ipaddress` de la biblioteca estándar, que acepta tanto prefijos (`/26`) como máscaras en notación decimal punteada. Como `ipaddress` también acepta una *hostmask* (wildcard) después de la `/` y la convierte en silencio, el programa compara la máscara resultante con la entrada: si no coinciden, la entrada era una wildcard y se rechaza.

**Validación de la wildcard:** se hace por bits. Los 4 octetos se juntan en un entero de 32 bits y se verifica:

```python
num & (num + 1) == 0
```

Una wildcard válida es una serie de ceros seguida de unos contiguos, o sea un número de la forma 2ⁿ − 1. Al sumarle 1, el acarreo en cascada apaga todos esos unos y enciende el bit siguiente, así que ningún bit queda encendido en los dos números y el AND da 0.

```
.63 → 00111111 & 01000000 = 00000000  ✔ válida
.5  → 00000101 & 00000110 = 00000100  ✘ inválida
```

## Contexto

Reto de práctica de Redes (CCNA 2 — ACLs) dentro de una serie de "código del día".
