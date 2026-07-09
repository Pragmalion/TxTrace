# TxTrace

**Crypto Address Transaction Investigator** — инструмент для трассировки и анализа Ethereum/Bitcoin адресов.

## Features

- Поддержка ETH (Etherscan API) и BTC (Blockchain.com API)
- Анализ баланса, статистики транзакций, топ контрагентов
- Визуализация графа связей (NetworkX + Matplotlib)
- Проверка адреса по базе известных скам-кошельков
- Экспорт отчётов в JSON и HTML

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Ethereum адрес (нужен API-ключ Etherscan)
export ETHERSCAN_KEY=your_key_here
python -m TxTrace 0x8576acc5c05d6ce88f4e49bf65bdf0c62f91353c

# Bitcoin адрес
python -m TxTrace bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq

# Кастомный лимит транзакций и папка для отчётов
python -m TxTrace 0x... --limit 100 --output ./reports

# Отключить генерацию графа
python -m TxTrace 0x... --no-graph
```

## Project Structure

```
TxTrace/
├── TxTrace/
│   ├── cli.py          # CLI точка входа
│   ├── analyzer.py     # Анализ транзакций
│   ├── graph.py        # Построение графа связей
│   ├── scam_check.py   # Проверка по скам-базам
│   ├── reporter.py     # Генерация отчётов (JSON/HTML)
│   └── fetchers/
│       ├── etherscan.py
│       └── blockchain.py
├── data/
│   └── known_scam.json
├── requirements.txt
└── README.md
```
