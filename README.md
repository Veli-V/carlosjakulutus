# Carlosjapyhimykset 🍺🚗

Seuraa ja analysoi oluen juontia ja auton polttoaineen kulutusta. Sovellus laskee automaattisesti kulutuksia per 100km sekä polttoaineelle että oluille.

## Ominaisuudet

- 📝 Kirjaa oluiden juonti henkilöittäin
- ⛽ Kirjaa auton tankkaukset ja ajetut kilometrit
- 📊 Laske automaattisesti:
  - Auton polttoaineen kulutus (l/100km)
  - Henkilöiden oluen kulutus (oluet/100km)
- 💻 Moderni web-käyttöliittymä
- 📈 Interaktiiviset tilastot ja kaaviot
- 📱 Responsiivinen mobiilisuunnittelu
- 🗄️ PostgreSQL tietokanta
- 🚀 Redis välimuisti
- 🐳 Docker Compose kehitysympäristö
- 📖 Automaattinen API dokumentaatio

## Pika-aloitus

### Docker Compose (suositeltu)

```bash
# Kloonaa repo
git clone <repo-url>
cd carlosjapyhimykset

# Kopioi ympäristömuuttujat
cp .env.example .env

# Käynnistä palvelut
docker-compose up -d

# Sovellus käytettävissä osoitteessa http://localhost:8000
# API dokumentaatio: http://localhost:8000/docs
```

### Paikallinen kehitys

```bash
# Asenna riippuvuudet
pip install -r requirements.txt

# Käynnistä PostgreSQL ja Redis (esim. Docker)
docker run -d --name postgres -e POSTGRES_DB=carlosjapyhimykset -e POSTGRES_USER=user -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Käynnistä sovellus
uvicorn app.main:app --reload
```

## Web-käyttöliittymä

Sovelluksessa on moderni web-käyttöliittymä, joka tarjoaa:

- **Kirjaus-sivu**: Helppo lomake oluiden ja tankkausten kirjaamiseen
- **Tilasto-sivu**: Interaktiiviset kaaviot ja kulutusanalyysit
- **Historia-sivu**: Listaus kaikista kirjauksista

Käyttöliittymä on responsiivinen ja toimii kaikilla laitteilla.

## API-käyttö

### Kirjaa olut

```bash
curl -X POST "http://localhost:8000/api/v1/beer" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Matti",
    "beer_count": 2.0,
    "location": "Kotona",
    "notes": "Lauantai-ilta"
  }'
```

### Kirjaa tankkaus

```bash
curl -X POST "http://localhost:8000/api/v1/fuel" \
  -H "Content-Type: application/json" \
  -d '{
    "fuel_liters": 45.5,
    "odometer_reading": 125430.5,
    "location": "Shell Kehä I",
    "fuel_price_per_liter": 1.75
  }'
```

### Hae kulutustilastoja

```bash
# Auton polttoaineen kulutus
curl "http://localhost:8000/api/v1/stats/fuel-consumption/Toyota%20Corolla"

# Henkilön oluen kulutus per 100km
curl "http://localhost:8000/api/v1/stats/beer-consumption/Matti"

# Yhteenveto kaikista tilastoista
curl "http://localhost:8000/api/v1/stats/summary?days=30"
```

## API Dokumentaatio

Interaktiivinen API dokumentaatio löytyy osoitteesta:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Projektin rakenne

```
carlosjapyhimykset/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI sovellus
│   ├── config.py            # Konfiguraatio
│   ├── database.py          # Tietokantayhteys
│   ├── models.py            # SQLAlchemy mallit
│   ├── schemas.py           # Pydantic skemat
│   ├── redis_client.py      # Redis asiakasohjelma
│   └── routers/
│       ├── __init__.py
│       ├── beer.py          # Olut-endpointit
│       ├── fuel.py          # Tankkaus-endpointit
│       └── stats.py         # Tilasto-endpointit
├── static/                  # Frontend tiedostot
│   ├── index.html          # Pääsivu
│   ├── style.css           # CSS-tyylit
│   └── script.js           # JavaScript-toiminnallisuus
├── docker-compose.yml       # Docker Compose konfiguraatio
├── Dockerfile              # Docker image määritys
├── requirements.txt        # Python riippuvuudet
├── alembic.ini            # Tietokanta migraatiot
├── .env.example           # Ympäristömuuttuja mallipohja
└── README.md              # Tämä tiedosto
```

## Ympäristömuuttujat

Kopioi `.env.example` tiedosto `.env` nimellä ja muokkaa tarvittaessa:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/carlosjapyhimykset
REDIS_URL=redis://localhost:6379/0
DEBUG=true
```

## Kehitys

### Tietokanta migraatiot

```bash
# Luo uusi migraatio
alembic revision --autogenerate -m "Kuvaus muutoksesta"

# Aja migraatiot
alembic upgrade head
```

### Testit

```bash
# Asenna test-riippuvuudet
pip install pytest pytest-asyncio httpx

# Aja testit
pytest
```

## Teknologiat

- **[FastAPI](https://fastapi.tiangolo.com/)** - Moderni web-sovelluskehys
- **[SQLAlchemy](https://www.sqlalchemy.org/)** - SQL ORM
- **[PostgreSQL](https://www.postgresql.org/)** - Relaatiotietokanta
- **[Redis](https://redis.io/)** - In-memory tietorakenne
- **[Pydantic](https://pydantic.dev/)** - Datan validointi
- **[Alembic](https://alembic.sqlalchemy.org/)** - Tietokanta migraatiot
- **[Docker](https://www.docker.com/)** - Kontittaminen

## Lisenssi

MIT License

## Kehittäjät

Kehitetty rakkaudella Pythonilla 🐍