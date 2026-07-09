# TxTrace

**Crypto Address Transaction Investigator** — инструмент для трассировки и анализа Ethereum/Bitcoin адресов.

## Features

- Поддержка ETH (Etherscan API V2) и BTC (Blockstream API)
- Анализ баланса, статистики транзакций, топ контрагентов
- Интерактивный граф связей (PyVis)
- Проверка адреса по базе известных скам-кошельков (локально + CryptoScamDB API)
- CLI + Web-интерфейс (Flask)
- Экспорт отчётов в JSON и HTML

## Install

```bash
pip install -r requirements.txt
```

## CLI Usage

```bash
# Ethereum адрес (тут нужен API-ключ Etherscan)
export ETHERSCAN_KEY=your_key_here
python -m TxTrace 0xde0b295669a9fd93d5f28d9ec85e40f4cb697bae

# Bitcoin адрес
python -m TxTrace bc1qgdjqv0av3q56jvd82tkdjpy7gdp9ut8tlqmgr5

# Кастомный лимит и папка для отчётов
python -m TxTrace 0x... --limit 100 --output ./reports

# Отключение генерации графа
python -m TxTrace 0x... --no-graph
```

## Web Interface

```bash
python -m TxTrace.app
```
И идем на `http://127.0.0.1:5000` в браузере.


