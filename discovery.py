"""Local film discovery interface. No external services or viewer tracking."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from catalogue import GENRES, load_catalogue
from recommend import find_movie, rank


class Discovery:
    def __init__(self, movies):
        self.movies = tuple(movies)
        self.by_id = {m.row_id: m for m in movies}

    def search(self, query):
        q = query.strip().casefold()
        if not q or len(q) > 150:
            return []
        matches = [m for m in self.movies if q in m.title.casefold()]
        matches.sort(key=lambda m: (m.title.casefold() != q,
                                    not m.title.casefold().startswith(q),
                                    m.title.casefold(), m.row_id))
        return [{"row_id": m.row_id, "title": m.title,
                 "genres": sorted(m.genres)} for m in matches[:30]]

    def recommendations(self, row_id=None, genres=(), limit=12):
        if not 1 <= limit <= 50 or bool(row_id) == bool(genres):
            raise ValueError("Select one film or at least one genre; limit must be 1–50")
        if row_id:
            seed = self.by_id.get(row_id)
            if seed is None:
                raise ValueError("Unknown film identifier")
            excluded = [m.row_id for m in self.movies
                        if m.title.casefold() == seed.title.casefold()]
            results = rank(self.movies, seed.genres, limit, excluded, seed.overview)
            context = {"title": seed.title, "row_id": seed.row_id,
                       "genres": sorted(seed.genres), "uses_plot": bool(seed.overview)}
        else:
            results = rank(self.movies, genres, limit)
            context = {"genres": sorted(set(genres)), "uses_plot": False}
        # Return catalogue metadata only; never transmit the underlying plot text.
        return {"context": context, "results": results}


def make_handler(discovery):
    html = Path(__file__).with_name("discovery.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def send_body(self, status, body, mime):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def json_response(self, status, payload):
            self.send_body(status, json.dumps(payload, allow_nan=False).encode(),
                           "application/json; charset=utf-8")

        def do_GET(self):
            url = urlsplit(self.path)
            try:
                query = parse_qs(url.query, max_num_fields=30)
                if url.path == "/":
                    self.send_body(200, html, "text/html; charset=utf-8")
                elif url.path == "/api/catalogue":
                    self.json_response(200, {"films": len(discovery.movies),
                                             "genres": sorted(GENRES)})
                elif url.path == "/api/search":
                    self.json_response(200, discovery.search(query.get("q", [""])[0]))
                elif url.path == "/api/recommend":
                    self.json_response(200, discovery.recommendations(
                        row_id=query.get("id", [None])[0], genres=query.get("genre", []),
                        limit=int(query.get("limit", ["12"])[0])))
                else:
                    self.json_response(404, {"error": "Not found"})
            except ValueError as exc:
                self.json_response(400, {"error": str(exc)})

        def log_message(self, *args):
            pass  # Do not log viewer searches.

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    movies, _ = load_catalogue()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(Discovery(movies)))
    print(f"Film discovery: http://127.0.0.1:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
