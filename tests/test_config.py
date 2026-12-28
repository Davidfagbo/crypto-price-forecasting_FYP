from pathlib import Path
import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "settings.yaml"
REQUIRED_COIN_KEYS = {"name", "binance_symbol", "coingecko_id"}


def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


def test_config_lists_five_coins():
    config = load_config()
    assert len(config["coins"]) == 5


def test_each_coin_has_required_keys():
    for coin in load_config()["coins"]:
        missing = REQUIRED_COIN_KEYS - coin.keys()
        assert not missing, f"{coin.get('name', coin)} is missing {missing}"


def test_no_duplicate_symbols():
    symbols = [c["binance_symbol"] for c in load_config()["coins"]]
    assert len(symbols) == len(set(symbols))