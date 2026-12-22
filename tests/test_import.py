def test_public_api():
    import pywod

    for name in (
        "WordOfTheDay",
        "word_of_the_day", "get_from", "list_sources", "available_languages",
        "sources_for",
        "Provider", "register", "registry", "get_provider_class",
        "Transport", "default_transport",
        "wod_id", "id_from_wod", "wod_to_extra",
        "__version__",
    ):
        assert hasattr(pywod, name), name
        assert name in pywod.__all__


def test_version():
    from importlib.metadata import version

    import pywod

    assert pywod.__version__ == version("pywod")


def test_all_providers_registered():
    import pywod

    expected = {
        "merriam_webster", "free_dictionary", "transparent",
        "wiktionary", "urban_dictionary", "wordnik",
    }
    assert expected <= set(pywod.list_sources())
