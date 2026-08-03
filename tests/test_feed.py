from pywod.providers.feed import doc_text, first_item, item_text, pub_date


def test_first_item_returns_inner_xml():
    xml = "<rss><channel><item><title>a</title></item><item><title>b</title></item></channel></rss>"
    assert "<title>a</title>" in first_item(xml)
    assert "<title>b</title>" not in first_item(xml)


def test_item_text_unwraps_cdata():
    frag = "<title><![CDATA[cohort]]></title>"
    assert item_text(frag, "title") == "cohort"


def test_item_text_missing_tag_returns_empty():
    assert item_text("<title>x</title>", "link") == ""


def test_doc_text_returns_none_when_absent():
    assert doc_text("<xml></xml>", "word") is None


def test_pub_date_parses_rfc2822_to_iso():
    frag = "<pubDate>Fri, 29 May 2026 01:00:01 -0400</pubDate>"
    assert pub_date(frag) == "2026-05-29"


def test_pub_date_missing_returns_none():
    assert pub_date("<title>x</title>") is None


def test_pub_date_malformed_returns_none():
    assert pub_date("<pubDate>not a date</pubDate>") is None
