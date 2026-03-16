# 🛡 Anti-Fraud Telegram Bot

**Production-ready Telegram бот для захисту від онлайн-шахрайства в Україні**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.7-green.svg)](https://aiogram.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Що робить бот

Автоматично перевіряє на шахрайство:

- 🌐 **Веб-сайти** — WHOIS, SSL, DNS, blacklist, HTML-аналіз, OSINT
- 📞 **Телефони України** — оператор, база спам-номерів, OSINT пошук
- 💬 **SMS повідомлення** — AI-аналіз фішингу (UA/RU/EN)
- 📧 **Email адреси** — репутація, витоки даних, MX аналіз

### Risk Score: 0–100
| Бал | Рівень | Опис |
|-----|--------|------|
| 0–19 | ✅ SAFE | Безпечно |
| 20–44 | ⚠️ SUSPICIOUS | Підозрілий |
| 45–69 | 🔴 HIGH RISK | Висока небезпека |
| 70–100 | 🚨 SCAM | Шахрайство |

---

## 🏗 Архітектура

```
┌─────────────────────────────────────────────────────┐
│                   TELEGRAM BOT                       │
│              (aiogram 3, async)                     │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              ANALYSIS SERVICE                        │
│         (Orchestrator, asyncio)                     │
└──┬────────┬────────┬────────┬─────────────┬─────────┘
   │        │        │        │             │
┌──▼──┐ ┌──▼──┐ ┌──▼──┐ ┌──▼──┐     ┌────▼────┐
│WHOIS│ │DNS  │ │SSL  │ │HTML │     │   AI    │
│     │ │     │ │     │ │Scan │     │ Module  │
└──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘     └────┬────┘
   │        │        │        │             │
┌──▼────────▼────────▼────────▼─────────────▼─────────┐
│                THREAT INTELLIGENCE                   │
│  VirusTotal | GSB | PhishTank | URLHaus | ThreatFox  │
│  AbuseIPDB | OTX | OpenPhish | Spamhaus | GreyNoise  │
└─────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│           RISK AGGREGATOR (AI Ensemble)              │
│      Rule-based + ML + Threat Intelligence           │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│         PostgreSQL + Redis Cache                     │
└─────────────────────────────────────────────────────┘
```

### Мікросервіси

| Сервіс | Опис | Порт |
|--------|------|------|
| `bot` | Telegram bot (polling) | — |
| `api` | FastAPI REST API | 8000 |
| `worker` | Celery workers (2 replicas) | — |
| `redis` | Cache + Message broker | 6379 |
| `postgres` | Основна БД | 5432 |
| `prometheus` | Метрики | 9090 |
| `grafana` | Дашборди | 3000 |
| `flower` | Celery monitor | 5555 |

---

## ⚡ Швидкий старт

### Передумови
- Docker 24+
- Docker Compose 2.20+
- 2GB RAM мінімум

### 1. Клонування та налаштування

```bash
git clone <repo-url>
cd antifraud-bot

# Копіювати конфіг
cp .env.example .env

# Відредагувати .env
nano .env
```

### 2. Мінімальний .env (обов'язково)

```env
TELEGRAM_BOT_TOKEN=your_token_from_botfather
POSTGRES_PASSWORD=your_secure_password
SECRET_KEY=run: openssl rand -hex 32
```

### 3. Запуск

```bash
docker compose up -d

# Перевірити логи
docker compose logs -f bot

# Стан сервісів
docker compose ps
```

---

## 🔑 API Ключі (всі безкоштовні)

### Обов'язкові (без них зменшується точність)

| Сервіс | Free Tier | Реєстрація |
|--------|-----------|------------|
| **VirusTotal** | 500/день, 4/хв | https://virustotal.com/gui/join-us |
| **Google Safe Browsing** | 10,000/день | https://console.cloud.google.com |
| **AbuseIPDB** | 1,000/день | https://www.abuseipdb.com/register |
| **AlienVault OTX** | Безліміт | https://otx.alienvault.com/api |

### Рекомендовані

| Сервіс | Free Tier | Реєстрація |
|--------|-----------|------------|
| **PhishTank** | Безліміт | https://phishtank.com/api_info.php |
| **EmailRep** | 1,000/день | https://emailrep.io/key |
| **GreyNoise** | Community tier | https://viz.greynoise.io/signup |
| **HaveIBeenPwned** | Rate limited | https://haveibeenpwned.com/API/Key |

### Без API ключа (працюють завжди)
- ✅ **URLHaus** — безкоштовно, без реєстрації
- ✅ **ThreatFox** — безкоштовно, без реєстрації
- ✅ **OpenPhish** — публічний feed
- ✅ **crt.sh** — Certificate Transparency logs
- ✅ **Spamhaus DNSBL** — DNS-based lookup
- ✅ **DuckDuckGo** — OSINT пошук

---

## 🔍 Система виявлення шахрайства

### 1. Domain Age Detection
```
< 7 днів  → +50 балів ризику
< 30 днів → +35 балів
< 90 днів → +20 балів
```
> 80% фішингових сайтів живуть < 30 днів

### 2. Brand Impersonation Detection
Перевіряє 50+ українських та міжнародних брендів:
- **Банки**: ПриватБанк, Monobank, Ощадбанк, ПУМБ...
- **Послуги**: OLX, Rozetka, Нова Пошта, Дія...
- **Міжнародні**: Google, Apple, Microsoft, Binance...

Алгоритм:
1. Точне співпадіння назви бренду
2. Fuzzy matching (typosquatting: pr1vatbank, monobenk)
3. Homoglyph detection (кирилиця замість латиниці)
4. Підозрілі суфікси: -login, -verify, -secure, -payment

### 3. AI Phishing Text Detector
- **Rule-based**: 100+ regex патернів (UA/RU/EN)
- **ML класифікація**: TF-IDF + Logistic Regression
- **Ensemble**: 70% rules + 30% ML

Виявляє:
- Банківське шахрайство
- Фішингові SMS
- Призові сками
- Соціальну інженерію

---

## 🏛 Структура проєкту

```
antifraud-bot/
├── main.py                          # Entry point
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
│
├── config/
│   └── settings.py                  # Pydantic settings
│
├── bot/
│   ├── handlers/
│   │   └── main_handler.py          # Telegram handlers + rate limiting
│   └── formatters.py                # Beautiful report formatting
│
├── services/
│   ├── analysis_service.py          # Main orchestrator
│   ├── domain_analyzer.py           # WHOIS + DNS + SSL
│   ├── threat_intel.py              # 11 threat intel APIs
│   ├── html_analyzer.py             # HTML phishing detection
│   ├── brand_detector.py            # Brand impersonation engine
│   ├── ai/
│   │   ├── text_analyzer.py         # ML phishing text analysis
│   │   └── risk_aggregator.py       # Ensemble risk scoring
│   └── osint/
│       └── phone_email_checker.py   # Phone + email OSINT
│
├── database/
│   ├── models.py                    # SQLAlchemy async models
│   ├── cache.py                     # Redis cache manager
│   └── init.sql                     # DB initialization
│
├── utils/
│   ├── detector.py                  # Auto input type detection
│   └── http_client.py               # Async HTTP with rate limiting
│
├── workers/
│   ├── celery_config.py             # Celery configuration
│   └── tasks.py                     # Background tasks
│
├── api/
│   └── app.py                       # FastAPI + Prometheus metrics
│
└── monitoring/
    └── prometheus.yml               # Prometheus config
```

---

## 📊 Масштабування

### До 1,000,000 користувачів

```bash
# Горизонтальне масштабування workers
docker compose up -d --scale worker=8

# Масштабування API
docker compose up -d --scale api=4

# Bot може бути тільки в 1 екземплярі (polling)
# Для webhook режиму - необмежено
```

### Продуктивність
- **Redis cache**: зменшує навантаження на API на ~70%
- **Celery workers**: обробка тисяч задач паралельно
- **Connection pooling**: SQLAlchemy async + asyncpg
- **Rate limiting**: захист від зловживань

---

## 📈 Моніторинг

### Grafana Dashboard
```
http://localhost:3000
Login: admin
Password: (значення GRAFANA_PASSWORD з .env)
```

### Prometheus Metrics
```
http://localhost:9090
```

### Celery Flower
```
http://localhost:5555
```

### API Health Check
```bash
curl http://localhost:8000/health
```

---

## 🔒 Безпека

- Rate limiting: 5 запитів/хв на користувача
- Всі HTTP запити з timeout 15с
- Кешування результатів (зменшує API abuse)
- Input validation та sanitization
- Non-root Docker user
- Secrets через environment variables

---

## 🛠 Розробка

```bash
# Локальний запуск без Docker
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Редагуємо .env з локальними налаштуваннями
python main.py
```

---

## 📝 Ліцензія

MIT License — використовуйте для некомерційних та комерційних проєктів.

---

*Бот розроблений для захисту українців від онлайн-шахрайства.*
---

## 👨‍💻 Про розробника

Я — **Volodymyr**, Python-розробник та засновник цього проєкту. Спеціалізуюся на створенні складних асинхронних систем, архітектурі баз даних та автоматизації кібербезпеки. 

Моя мета — розробка високонавантажених рішень, що роблять цифровий простір безпечнішим.

**Зв'язок зі мною:**
- 📬 **Telegram**: [@volodymyr_koval7](https://t.me/volodymyr_koval7)

