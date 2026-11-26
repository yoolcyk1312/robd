"""Test odczytu panelu na działającym stanowisku A. Uruchom po imporcie."""
from html.parser import HTMLParser
from urllib.request import urlopen

BASE = "http://127.0.0.1:8501"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.targets.append(dict(attrs).get("href", ""))


def read(path, marker):
    with urlopen(BASE + path, timeout=120) as response:
        content = response.read().decode("utf-8")
    if marker not in content:
        raise RuntimeError(f"Brak oczekiwanego wyniku dla {path}: {marker}")
    print(f"OK {path}")
    return content


def main():
    read("/", "Nazwa przystanku")
    lines = read("/linie", "Liczba linii według węzła")
    links = Links()
    links.feed(lines)
    route_url = next((url for url in links.targets if url.startswith("/mapa?route=")), None)
    if not route_url:
        raise RuntimeError("W panelu brakuje zaimportowanych linii.")
    read(route_url, "Trasa i rozkład kursu")
    read("/mapa", 'id="mapdata"')
    read("/polaczenia", "Połączenia bezpośrednie")
    read("/polaczenia", "Z przystanku")
    read("/analizy", "Średnia liczba kursów")
    read("/historia", "Okres porównawczy")
    read("/wezly", "Pomiary dostępu")
    # Źródło miejskie może nie zwrócić bieżących pozycji.
    read("/gps", 'aria-current="page"')
    print("Panel przeszedł próbę odczytu. Dostępność świeżych pozycji sprawdź w zakładce GPS.")


if __name__ == "__main__":
    main()
