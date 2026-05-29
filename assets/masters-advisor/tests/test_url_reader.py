from masters_advisor.url_reader import TextExtractor, fallback_program_from_url, infer_program_name, looks_like_antibot


def test_html_text_extractor() -> None:
    parser = TextExtractor()
    parser.feed(
        """
        <html>
          <head><title>MSc Artificial Intelligence - Example University</title></head>
          <body>
            <script>ignore me</script>
            <h1>MSc Artificial Intelligence</h1>
            <p>Courses include machine learning, data analysis and AI applications.</p>
          </body>
        </html>
        """
    )
    assert "Example University" in parser.title
    assert "machine learning" in parser.text
    assert "ignore me" not in parser.text


def test_infer_program_name() -> None:
    name = infer_program_name(
        "MSc Artificial Intelligence - Example University",
        "Study MSc Artificial Intelligence with machine learning modules.",
    )
    assert name == "MSc Artificial Intelligence"


def test_fallback_program_from_url() -> None:
    program = fallback_program_from_url(
        "https://example.edu/courses/msc-artificial-intelligence",
        region="UK",
        tuition_level="medium",
        reason="HTTP 404",
    )
    assert "Artificial Intelligence" in program.name
    assert "machine learning" in program.courses.lower()


def test_detect_antibot_page() -> None:
    assert looks_like_antibot("<title>Just a moment...</title>Enable JavaScript and cookies")
