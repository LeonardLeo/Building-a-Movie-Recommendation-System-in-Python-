import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
from catalogue import Movie
from discovery import Discovery, make_handler


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.movies = [Movie("1","Film",frozenset({"Crime","Drama"}),"bank robbery"),
                       Movie("2","Film",frozenset({"Crime","Drama"}),"other text"),
                       Movie("3","Another",frozenset({"Crime","Drama"}),"bank robbery"),
                       Movie("4","Comedy",frozenset({"Comedy"}),"jokes")]
        self.app = Discovery(self.movies)

    def test_search_exact_and_ambiguous(self):
        self.assertEqual([r["row_id"] for r in self.app.search(" FILM ")],["1","2"])
        self.assertEqual(self.app.search(""),[])
        self.assertEqual(self.app.search("unknown"),[])

    def test_title_exclusions_and_privacy(self):
        response = self.app.recommendations(row_id="1")
        self.assertEqual([r["row_id"] for r in response["results"]],["3"])
        self.assertAlmostEqual(response["results"][0]["plot_similarity"],1)
        self.assertNotIn("bank robbery",json.dumps(response))

    def test_genres_and_invalid_queries(self):
        r=self.app.recommendations(genres=["Comedy"])
        self.assertEqual(r["results"][0]["row_id"],"4")
        self.assertIsNone(r["results"][0]["plot_similarity"])
        for kwargs in ({},{"row_id":"bad"},{"row_id":"1","genres":["Crime"]},
                       {"genres":["Crime"],"limit":51},{"genres":["bad"]}):
            with self.assertRaises(ValueError):
                self.app.recommendations(**kwargs)

    def test_http_contract(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(self.app))
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base=f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base+"/api/search?q=Film",timeout=5) as response:
                self.assertEqual(len(json.load(response)),2)
                self.assertEqual(response.headers["Cache-Control"],"no-store")
            with urlopen(base+"/",timeout=5) as response:
                self.assertIn(b"Film discovery",response.read())
                self.assertIn("frame-ancestors",response.headers["Content-Security-Policy"])
            for path,status in [("/api/recommend?id=bad",400),("/movies_genre.csv",404)]:
                with self.assertRaises(HTTPError) as error:
                    urlopen(base+path,timeout=5)
                self.assertEqual(error.exception.code,status)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
