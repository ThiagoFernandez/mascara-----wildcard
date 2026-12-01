import argparse
import ipaddress


def argument_parser():
    parser = argparse.ArgumentParser(description="Mascara <---> Wildcard")
    parser.add_argument("-m", "--mascara", default=None)
    parser.add_argument("-w", "--wildcard", default=None)
    return parser.parse_args()


def validar_mascara(entrada: str) -> str | None:
    ent = str(entrada).strip().lstrip("/")
    try:
        red = ipaddress.IPv4Network(f"0.0.0.0/{ent}")
        if "." in ent and str(red.netmask) != str(ipaddress.IPv4Address(ent)):
            return None
        return str(red.netmask)
    except ValueError:
        return None


def get_octetos(m_w: str) -> list[int] | None:
    try:
        return [int(octeto) for octeto in m_w.split(".")]
    except ValueError:
        return None


def validar_wildcard(octetos: list[int] | None) -> bool:
    if not octetos or len(octetos) != 4:
        return False

    num = 0
    for octeto in octetos:
        if octeto < 0 or octeto > 255:
            return False
        num = (num << 8) | octeto

    return (num & (num + 1)) == 0


def get_resultado(octetos: list[int]) -> str:
    return ".".join(str(255 - octeto) for octeto in octetos)


def transformacion(args) -> dict[str, str]:
    resultados = {}

    if args.mascara is not None:
        mascara = validar_mascara(args.mascara)
        if mascara:
            octetos = get_octetos(mascara)
            resultados["mascara"] = get_resultado(octetos)
        else:
            resultados["mascara"] = "Invalida"

    if args.wildcard is not None:
        octetos = get_octetos(args.wildcard)
        if validar_wildcard(octetos):
            resultados["wildcard"] = get_resultado(octetos)
        else:
            resultados["wildcard"] = "Invalida"

    return resultados


def main():
    args = argument_parser()
    resultados = transformacion(args)

    if "mascara" in resultados:
        print(f"mascara: {args.mascara} ---> wildcard: {resultados['mascara']}")
    if "wildcard" in resultados:
        print(
            f"wildcard: {args.wildcard} ---> mascara: {resultados['wildcard']}"
        )


if __name__ == "__main__":
    main()