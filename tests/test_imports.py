def test_import_package():
    import importlib
    pkg = importlib.import_module("nyc_coli")
    assert pkg is not None


