import unittest
from crawl import *


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_normalize_url_strips_query_and_fragment(self):
        input_url = "https://www.boot.dev/blog/path?utm_source=test#comments"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_without_path(self):
        input_url = "https://www.boot.dev"
        actual = normalize_url(input_url)
        expected = "www.boot.dev"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_h2_fallback(self):
        input_body = "<html><body><h2>Subtitle</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Subtitle"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_prefers_h1_over_h2(self):
        input_body = "<html><body><h2>Subtitle</h2><h1>Main Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Main Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_missing_returns_empty(self):
        input_body = "<html><body><p>No headings here.</p></body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_nested_markup(self):
        input_body = "<html><body><h1>Hello <span>World</span></h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Hello World"
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_without_main(self):
        input_body = (
            "<html><body><p>First paragraph.</p><p>Second paragraph.</p></body></html>"
        )
        actual = get_first_paragraph_from_html(input_body)
        expected = "First paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_without_p_falls_back(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main><div>No paragraph in main.</div></main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Outside paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_nested_markup(self):
        input_body = "<html><body><main><p>Hello <strong>bold</strong> world.</p></main></body></html>"
        actual = get_first_paragraph_from_html(input_body)
        expected = "Hello bold world."
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_skips_missing_or_empty_href(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <a>No href</a>
            <a href="">Empty href</a>
            <a href="/about">About</a>
        </body></html>"""
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/about"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative_without_leading_slash(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="blog/post">Post</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog/post"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_base_url_with_trailing_slash(self):
        input_url = "https://crawler-test.com/"
        input_body = '<html><body><a href="/about">About</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/about"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_skips_missing_or_empty_src(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <img alt="No src">
            <img src="" alt="Empty src">
            <img src="/logo.png" alt="Logo">
        </body></html>"""
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative_without_leading_slash(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="images/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/images/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_absolute_preserved(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://cdn.example.com/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://cdn.example.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
