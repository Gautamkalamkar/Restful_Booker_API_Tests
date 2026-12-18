# Restful Booker API Tests

[![API Tests](https://github.com/Gautamkalamkar/Restful_Booker_API_Tests/actions/workflows/main.yml/badge.svg)](https://github.com/Gautamkalamkar/Restful_Booker_API_Tests/actions/workflows/main.yml)

An automated API test suite for the publicly hosted [Restful Booker](https://restful-booker.herokuapp.com) service. It exercises authentication, full booking CRUD, response schema validation and negative/edge cases using Python, `pytest` and `requests`, with Allure results produced on every run.

**Current status:** 18 tests, all passing (~20s against the live API).

---

## Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Test Coverage](#test-coverage)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Getting Started](#getting-started)
- [Running the Tests](#running-the-tests)
- [Test Data & Fixtures](#test-data--fixtures)
- [Allure Reporting](#allure-reporting)
- [Continuous Integration](#continuous-integration)
- [Notes & Known Limitations](#notes--known-limitations)
- [Roadmap](#roadmap)

---

## Overview

The suite targets the REST API at `https://restful-booker.herokuapp.com` and validates:

- **Authentication** — the `/auth` endpoint issues a token for valid credentials and rejects invalid ones.
- **Booking lifecycle** — create, read, update (full `PUT` and partial `PATCH`), and delete a booking, including verification that a deleted booking is gone.
- **Response contracts** — the booking object conforms to a JSON Schema (required fields, nested `bookingdates`, primitive types).
- **Negative behaviour** — non-existent booking IDs, missing required fields, wrong field types, and unauthenticated deletes.

Tests are written in a flat, readable style: each test performs its own request and asserts on status codes and response bodies. Shared setup lives in `conftest.py` as pytest fixtures, and any booking created for a test is cleaned up in teardown so tests remain independent.

## Tech Stack

| Component | Purpose |
| --- | --- |
| [Python 3.12+](https://www.python.org/) | Runtime (CI uses 3.12; verified locally on 3.13) |
| [pytest](https://docs.pytest.org/) | Test runner, fixtures and parametrization |
| [requests](https://requests.readthedocs.io/) | HTTP client for API calls |
| [jsonschema](https://python-jsonschema.readthedocs.io/) | Contract/schema validation of responses |
| [allure-pytest](https://allurereport.org/docs/pytest/) | Generates Allure result files during the run |
| [GitHub Actions](https://github.com/features/actions) | CI pipeline on every push and pull request |

## Test Coverage

| File | Tests | What it verifies |
| --- | ---: | --- |
| `tests/test_auth.py` | 2 | Valid `admin` / `password123` credentials return `200` with a `token`; invalid credentials return no token. |
| `tests/test_booking_crud.py` | 5 | `POST /booking` creates a booking; `GET` returns it; `PUT` replaces it; `PATCH` updates a single field without disturbing others; `DELETE` returns `201` and the booking is subsequently `404`. |
| `tests/test_schema.py` | 1 | The booking response matches `BOOKING_SCHEMA` — required fields (`firstname`, `lastname`, `totalprice`, `bookingdates`), types, and nested `checkin`/`checkout`. |
| `tests/test_negative.py` | 10 | Parametrized non-existent IDs (`-1`, `0`, `9999999`) return `404 Not Found`; each required field removed in turn yields `500`; a string field sent as an integer yields `500`; `DELETE` without a token yields `403`. |
| **Total** | **18** | |

### Covered endpoints

| Endpoint | Method(s) | Coverage |
| --- | --- | --- |
| `/auth` | `POST` | Valid + invalid credentials |
| `/booking` | `POST` | Happy path, missing fields, wrong types |
| `/booking/{id}` | `GET` | Existing, non-existent, post-delete |
| `/booking/{id}` | `PUT` | Full update (authenticated) |
| `/booking/{id}` | `PATCH` | Partial update (authenticated) |
| `/booking/{id}` | `DELETE` | Authenticated delete, unauthenticated delete |

## Project Structure

```
Restful-Booker/
├── .github/
│   └── workflows/
│       └── main.yml              # CI: install deps, run pytest, upload Allure results
├── tests/
│   ├── test_auth.py              # Authentication tests
│   ├── test_booking_crud.py      # Create / read / update / patch / delete
│   ├── test_negative.py          # Invalid IDs, missing fields, bad types, no auth
│   └── test_schema.py            # JSON Schema contract validation
├── conftest.py                   # Base URL, token, payload and booking fixtures
├── pytest.ini                    # Test paths and marker registration
├── requirements.txt              # Python dependencies
└── README.md
```

## Prerequisites

- Python **3.12 or newer**
- Network access to `https://restful-booker.herokuapp.com` (the suite runs against the live public API)
- *(Optional)* the [Allure command-line tool](https://allurereport.org/docs/install/) plus a Java runtime, only if you want to render HTML reports locally

## Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/Gautamkalamkar/Restful_Booker_API_Tests.git
cd Restful_Booker_API_Tests

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Running the Tests

```bash
# Run the full suite
pytest

# Verbose output with per-test names
pytest -v

# Run a single module
pytest tests/test_booking_crud.py

# Run a single test
pytest tests/test_auth.py::test_valid_credentials_returns_token

# Select tests by keyword
pytest -k "booking and not schema"

# Generate Allure result files
pytest --alluredir=allure-results
```

`pytest.ini` sets `testpaths = tests`, so plain `pytest` only collects the suite in `tests/`.

### Expected output

```
..................                                                       [100%]
18 passed in 20.22s
```

## Test Data & Fixtures

All shared setup is defined in `conftest.py`:

| Fixture | Scope | Description |
| --- | --- | --- |
| `base_url` | `session` | Returns the API root, `https://restful-booker.herokuapp.com`. |
| `token` | `session` | Authenticates once per run with `admin` / `password123` and returns the token, asserting that a token is present. |
| `json_payload` | `function` | A fresh, valid booking payload (`Ashish Deshpande`, price `500`, deposit paid, `2026-10-11` → `2026-10-18`, breakfast). Function scope means mutations in one test cannot leak into another. |
| `created_booking` | `function` | Creates a booking, yields its `bookingid`, then deletes it in teardown using the session token. This keeps tests independent and avoids leftover data. |

The credentials and base URL are the public demo values published by Restful Booker — they are intentionally hardcoded and are not secrets.

## Allure Reporting

`allure-pytest` is installed and CI passes `--alluredir=allure-results`, which writes raw JSON/XML result files (uploaded as the `Allure-Report` artifact on every workflow run). To view them locally:

```bash
pytest --alluredir=allure-results
allure serve allure-results        # opens an interactive HTML report
# or generate a static report:
allure generate allure-results --clean -o allure-report
```

## Continuous Integration

The workflow in `.github/workflows/main.yml` runs on every `push` and `pull_request`:

1. Checks out the repository (`actions/checkout`).
2. Sets up Python 3.12 (`actions/setup-python`).
3. Installs `requirements.txt`.
4. Runs `pytest --alluredir=allure-results`.
5. Uploads `allure-results` as the **Allure-Report** artifact — even when tests fail (`if: always()`).

Because the target is a public, shared API, CI depends on its availability and current behaviour; transient failures are possible if the service is rate-limited or reset.

## Notes & Known Limitations

- **Live, shared environment.** There is no local mock server: every run creates and deletes real records on the public demo API, so results can be affected by network latency or other users' activity.
- **Server-side validation is loose.** Restful Booker responds `500 Internal Server Error` (not `400 Bad Request`) for missing fields and wrong types, so the negative tests assert the server's actual behaviour rather than ideal REST semantics. If the service is fixed upstream, those assertions will need updating.
- **Markers are registered but unused.** `pytest.ini` declares `smoke` and `regression`, yet no test is currently tagged, so `-m smoke` selects nothing.
- **Orphan records.** `test_create_booking` intentionally asserts on a freshly created booking without using the `created_booking` fixture, so it does not clean up after itself; the other CRUD tests do.
- **Tracked bytecode.** `__pycache__/*.pyc` files are committed and there is no `.gitignore`; they should be untracked and ignored.
- **No local report rendering in CI.** CI uploads raw Allure results only; it does not generate the HTML report or publish it to GitHub Pages.

## Roadmap

- Apply `smoke` / `regression` markers and add `-m` based pipeline stages.
- Move `BASE_URL` and credentials to environment variables for targeting other environments.
- Add a `GET /booking` (list + filters) test module.
- Publish the Allure HTML report via GitHub Pages.
- Add `.gitignore` and remove committed `__pycache__` files.
- Introduce response-time assertions and a `pytest-html` summary for quick local feedback.
