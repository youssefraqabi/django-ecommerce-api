
# E-commerce REST API

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-84%20passed-brightgreen)
![CI](https://github.com/youssefraqabi/django-ecommerce-api/actions/workflows/ci.yml/badge.svg)

A production-oriented e-commerce REST API built with Python, Django, and Django REST Framework.

The project demonstrates backend engineering principles through secure authentication, product management, shopping cart operations, transactional checkout, inventory management, concurrency protection, automated testing, and containerized deployment.

## Table of Contents
- [Project Screenshots](#project-screenshots)

- [Key Features](#key-features)

## Project Screenshots

### Interactive API Documentation

![Swagger UI](docs/screenshots/swagger.png)

### Product and Inventory Management

![Django Admin](docs/screenshots/admin.png)

### Automated Testing

![Automated Tests](docs/screenshots/tests.png)

### Continuous Integration

![GitHub Actions](docs/screenshots/ci.png)

- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Database Design](#database-design)
- [API Endpoints](#api-endpoints)
- [Getting Started](#getting-started)
- [Authentication](#authentication)
- [Order Lifecycle](#order-lifecycle)
- [Concurrency and Data Integrity](#concurrency-and-data-integrity)
- [Testing](#testing)
- [Continuous Integration](#continuous-integration)
- [Production Configuration](#production-configuration)
- [Project Structure](#project-structure)
- [Future Improvements](#future-improvements)
- [Author](#author)

## Key Features

### Authentication and Authorization

- User registration and login.
- JWT access and refresh tokens.
- Protected user profiles.
- Role-based access control.
- Customer data isolation.
- Password validation and hashing.
- Case-insensitive email uniqueness enforced at the database level.

### Product Management

- Product and category management.
- Public product catalog.
- Administrator-only product modifications.
- Product search, filtering, ordering, and pagination.
- Price and inventory validation.
- Protection against deleting products referenced by existing orders.

### Shopping Cart

- Individual shopping carts for authenticated customers.
- Add, update, and remove cart items.
- Automatic subtotal and total calculations.
- Product availability and stock validation.
- Protection against concurrent cart modifications.

### Order Management

- Transactional checkout.
- Automatic inventory deduction.
- Order history and order details.
- Order price snapshots.
- Administrator-controlled order status updates.
- Validated order status transitions.
- Protection against duplicate checkout and inventory overselling.

### Infrastructure and Quality

- PostgreSQL database.
- Docker and Docker Compose.
- Separate development, testing, and production settings.
- Gunicorn production application server.
- WhiteNoise static file serving.
- Database health check endpoint.
- Swagger and ReDoc documentation.
- 84 automated tests.
- GitHub Actions continuous integration.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Programming language |
| Django 6.1 | Backend framework |
| Django REST Framework | REST API development |
| PostgreSQL 18 | Relational database |
| Simple JWT | Token-based authentication |
| django-filter | API filtering |
| psycopg | PostgreSQL database driver |
| drf-spectacular | OpenAPI documentation |
| Gunicorn | Production WSGI server |
| WhiteNoise | Static file serving |
| Docker | Application containerization |
| Docker Compose | Multi-container development |
| GitHub Actions | Continuous integration |
| Django Test Framework | Automated testing |

## Architecture

```mermaid
flowchart TD
    Client["API Client / Swagger / Postman"]
    Server["Gunicorn - Production WSGI"]
    DRF["Django REST Framework"]
    Users["Users"]
    Products["Products"]
    Cart["Shopping Cart"]
    Orders["Orders"]
    ORM["Django ORM"]
    DB[("PostgreSQL")]

    Client --> Server
    Server --> DRF
    DRF --> Users
    DRF --> Products
    DRF --> Cart
    DRF --> Orders
    Users --> ORM
    Products --> ORM
    Cart --> ORM
    Orders --> ORM
    ORM --> DB
```

The application follows a modular Django architecture. Each application is responsible for a specific business domain.

- `users`: authentication and user management.
- `products`: product catalog and categories.
- `cart`: shopping cart operations.
- `orders`: checkout and order management.
- `config`: application configuration and infrastructure.

The development environment uses Django's development server, while the production container uses Gunicorn.

## Database Design

```mermaid
erDiagram
    USER ||--o| CART : owns
    USER ||--o{ ORDER : places
    CATEGORY ||--o{ PRODUCT : contains
    CART ||--o{ CART_ITEM : contains
    PRODUCT ||--o{ CART_ITEM : references
    ORDER ||--o{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : references
```

The database uses relational constraints and transactions to maintain consistency between products, carts, orders, and inventory.

Order items preserve purchase-time prices so that later product price changes do not alter historical order totals.

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/users/register/` | Register a customer |
| POST | `/api/users/login/` | Obtain JWT tokens |
| POST | `/api/users/token/refresh/` | Refresh an access token |
| GET | `/api/users/profile/` | Retrieve authenticated user profile |

### Products


| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/categories/` | List categories |
| GET | `/api/products/` | List products |
| POST | `/api/products/` | Create a product (admin) |
| GET | `/api/products/{id}/` | Retrieve product details |
| PUT | `/api/products/{id}/` | Replace a product (admin) |
| PATCH | `/api/products/{id}/` | Update a product (admin) |
| DELETE | `/api/products/{id}/` | Delete a product (admin) |


Product filtering example:

```http
GET /api/products/?search=keyboard&ordering=price&page=1
```

### Shopping Cart

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/cart/` | Retrieve customer cart |
| POST | `/api/cart/items/` | Add a product to the cart |
| PATCH | `/api/cart/items/{id}/` | Update item quantity |
| DELETE | `/api/cart/items/{id}/delete/` | Remove a cart item |

### Orders

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/orders/checkout/` | Create an order from the cart |
| GET | `/api/orders/` | Retrieve customer order history |
| GET | `/api/orders/{id}/` | Retrieve order details |
| PATCH | `/api/orders/{id}/status/` | Update order status (admin) |

### Documentation and Administration

| Endpoint | Description |
|---|---|
| `/api/docs/` | Interactive Swagger documentation |
| `/api/redoc/` | ReDoc API reference |
| `/api/schema/` | OpenAPI schema |
| `/api/health/` | Database health check |
| `/admin/` | Django administration |

The complete API specification, including request bodies, response schemas, authentication requirements, and category endpoints, is available through Swagger and the committed `schema.yml` file.

## Getting Started

### Prerequisites

- Git
- Docker
- Docker Compose

Docker is the recommended installation method because it provides both Django and PostgreSQL without requiring a separate local database installation.

### 1. Clone the repository

```bash
git clone https://github.com/youssefraqabi/django-ecommerce-api.git
cd django-ecommerce-api
```

### 2. Configure environment variables

Linux or macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Replace the placeholder passwords in `.env` with your own values.

Generate a strong Django secret key using Python if Django is installed:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Alternatively, generate one with the official Python Docker image:

```bash
docker run --rm python:3.14.3-slim python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Store the generated value in `DJANGO_SECRET_KEY`.

Never commit the `.env` file or real credentials.

### 3. Start the application

```bash
docker compose up -d --build
```

Docker Compose initializes PostgreSQL, configures database roles, applies Django migrations, and starts the development server.

### 4. Create an administrator

```bash
docker compose exec web python manage.py createsuperuser
```

Use Django Admin to create categories and products for testing.

### 5. Access the application

| Service | URL |
|---|---|
| Product API | http://127.0.0.1:8001/api/products/ |
| Swagger UI | http://127.0.0.1:8001/api/docs/ |
| ReDoc | http://127.0.0.1:8001/api/redoc/ |
| Django Admin | http://127.0.0.1:8001/admin/ |
| Health check | http://127.0.0.1:8001/api/health/ |

### Useful Docker Commands

```bash
# Check container status
docker compose ps

# View application logs
docker compose logs -f web

# Apply database migrations
docker compose exec web python manage.py migrate

# Stop containers while preserving database data
docker compose down
```

Avoid using `docker compose down -v` unless you intentionally want to delete the local database volume.

## Authentication

Protected endpoints use JWT authentication.

Obtain an access token by sending a POST request to:

```http
POST /api/users/login/
Content-Type: application/json
```

```json
{
  "username": "customer",
  "password": "your-password"
}
```

The response contains an access token and a refresh token.

Include the access token in subsequent authenticated requests:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

For example, retrieve the authenticated customer's shopping cart:

```bash
curl http://127.0.0.1:8001/api/cart/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Swagger UI can also be used to authenticate and interact with protected endpoints.

## Order Lifecycle

Order status transitions are validated to prevent invalid business operations.

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Processing
    Pending --> Cancelled
    Processing --> Shipped
    Processing --> Cancelled
    Shipped --> Delivered
    Delivered --> [*]
    Cancelled --> [*]
```

Delivered and cancelled orders are terminal states.

## Concurrency and Data Integrity

A major focus of this project is maintaining data consistency when multiple requests execute simultaneously.

### Transactional Checkout

Checkout operations are executed inside a database transaction using `transaction.atomic()`.

The checkout process:

1. Locks the customer's shopping cart.
2. Validates cart contents and product availability.
3. Deducts inventory using conditional database updates.
4. Creates the order and order items.
5. Clears the shopping cart.
6. Commits the transaction.

If checkout fails, database changes are rolled back.

### Inventory Overselling Protection

```mermaid
sequenceDiagram
    participant A as Customer A
    participant B as Customer B
    participant DB as PostgreSQL

    Note over DB: One product remaining
    A->>DB: Conditional stock deduction
    B->>DB: Conditional stock deduction
    DB-->>A: Update successful
    Note over DB: Stock = 0
    DB-->>B: Update rejected
    Note over A,B: Only one checkout succeeds
```

The implementation uses:

- PostgreSQL row-level locking with `select_for_update()`.
- Atomic database transactions.
- Conditional inventory updates.
- Django `F()` expressions.
- Consistent cart locking across API mutations.
- Locked order status updates.
- Database-level uniqueness constraints.

These mechanisms protect the implemented API workflows against race conditions, lost updates, duplicate checkout, and inventory overselling.

## Testing

The project contains 84 automated tests covering business logic, authentication, authorization, database constraints, concurrency, and application health.

| Test suite | Tests |
|---|---:|
| Products | 14 |
| Users | 23 |
| Shopping cart | 15 |
| Orders | 29 |
| Application health | 3 |
| Total | 84 |

### Run the complete test suite

```bash
docker compose exec web python manage.py test --settings=config.test_settings
```

Tests use an isolated PostgreSQL test database and a dedicated test database role.

### Run individual test suites

```bash
docker compose exec web python manage.py test products --settings=config.test_settings

docker compose exec web python manage.py test users --settings=config.test_settings

docker compose exec web python manage.py test cart --settings=config.test_settings

docker compose exec web python manage.py test orders --settings=config.test_settings
```

### Test Coverage Areas

- Authentication and authorization.
- Input validation.
- Customer data isolation.
- Product deletion constraints.
- Cart operations.
- Order creation.
- Inventory management.
- Invalid order status transitions.
- Concurrent checkout requests.
- Concurrent cart modifications.
- Concurrent email registration.
- Database health endpoint.

## Continuous Integration

GitHub Actions runs automated validation on pushes and pull requests targeting the `main` branch.

```mermaid
flowchart TD
    A["Push / Pull Request"] --> B["Build Docker Image"]
    B --> C["Start Django and PostgreSQL"]
    C --> D["Django System Checks"]
    D --> E["Migration Checks"]
    E --> F["Automated Tests"]
    F --> G["OpenAPI Validation"]
    G --> H["Clean Up Containers"]
```

The workflow configuration is located at:

`.github/workflows/ci.yml`

The CI pipeline validates the development container and PostgreSQL integration. Automatic cloud deployment is not currently configured.

## Production Configuration

The project includes a separate production configuration and Dockerfile.

| Development | Production |
|---|---|
| `config/settings.py` | `config/production.py` |
| Django runserver | Gunicorn |
| `DEBUG=True` | `DEBUG=False` |
| Local HTTP | HTTPS enforcement |
| Development static serving | WhiteNoise |
| Development container | Non-root production container |

### Production Features

- Environment-based secret key.
- Explicit allowed hosts.
- HTTPS redirection.
- Secure session and CSRF cookies.
- HTTP security headers.
- Configurable HSTS.
- Configurable trusted reverse proxy.
- Configurable PostgreSQL SSL connection.
- Persistent database connections.
- Application logging.
- Configurable Gunicorn port and workers.
- Non-root Docker user.
- Automatic migration and static collection at startup.

### Build the production image

```bash
docker build -f Dockerfile.prod -t ecommerce-api-prod .
```

### Validate production settings

With a strong secret key and the required environment variables configured:

```bash
docker compose exec web python manage.py check --deploy --settings=config.production
```

The production image has been tested locally with Gunicorn, PostgreSQL, WhiteNoise, and simulated HTTPS requests.

A public deployment requires a trusted HTTPS reverse proxy, production database credentials, and appropriate host configuration.

HSTS subdomain enforcement and preloading are intentionally disabled until the final domain infrastructure is established.

## Project Structure

```text
django-ecommerce-api/
├── .github/
│   └── workflows/
│       └── ci.yml
├── cart/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── config/
│   ├── settings.py
│   ├── production.py
│   ├── test_settings.py
│   ├── schema_serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── docker/
│   ├── postgres/
│   │   └── 01-init.sql
│   └── entrypoint.prod.sh
├── orders/
├── products/
├── users/
├── .dockerignore
├── .env.example
├── .gitattributes
├── .gitignore
├── compose.yaml
├── Dockerfile
├── Dockerfile.prod
├── gunicorn.conf.py
├── manage.py
├── requirements.txt
├── schema.yml
└── README.md
```

## Future Improvements

- Public cloud deployment and continuous deployment.
- Payment gateway integration.
- Order cancellation inventory restoration.
- Redis caching.
- Celery background tasks.
- Transactional email delivery.
- API throttling and additional security hardening.
- Application monitoring and observability.
- Production image validation in CI.

## Project Status

The core backend, automated tests, API documentation, containerized development environment, continuous integration, and local production configuration are implemented.

Public cloud deployment is currently deferred.

This project was developed as a backend engineering portfolio project to demonstrate practical experience with REST API development, relational databases, application security, concurrency, testing, and containerization.

## Author

**Youssef Raqabi**

Backend Developer | Python | Django | REST APIs

- GitHub: [youssefraqabi](https://github.com/youssefraqabi)
- LinkedIn: [Youssef Raqabi](https://www.linkedin.com/in/youssef-raqabi/)
