def pytest_configure(config):
    config.addinivalue_line(
        "markers", "parking: маркер для тестов заезда и выезда с парковки"
    )