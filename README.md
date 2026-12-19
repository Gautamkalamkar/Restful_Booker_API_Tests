# Restful Booker API Tests

[![API Tests](https://github.com/Gautamkalamkar/Restful_Booker_API_Tests/actions/workflows/main.yml/badge.svg)](https://github.com/Gautamkalamkar/Restful_Booker_API_Tests/actions/workflows/main.yml)

Automated API tests for the public [Restful Booker](https://restful-booker.herokuapp.com) service, built with Python, `pytest`, `requests` and Allure. The suite covers authentication, booking CRUD, response schema validation and negative cases.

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

The suite tests the REST API at `https://restful-booker.herokuapp.com` and verifies:

- **Authentication** — valid credentials return a token; invalid credentials do not.
- **Booking lifecycle** — create, read, full update (`PUT`), partial update (`PATCH`), delete, and confirm the deleted booking is gone.
- **Response schema** — booking responses match a JSON Schema (required fields, types and nested `bookingdates`).
- **Negative behaviour** — non-existent booking IDs, missing required fields, wrong field types and unauthenticated deletes.

Shared setup lives in `conftest.py` as pytest fixtures. Tests are independent, and bookings created during tests are cleaned up in teardown.

## Tech Stack

| Component | Purpose |
| --- | --- |
| [Python 3.12+](https://www.python.org/) | Runtime (CI uses 3.12; verified locally on 3.13) |
| [pytest](https://docs.pytest.org/) | Test runner, fixtures and parametrization |
| [requests](https://requests.readthedocs.io/) | HTTP client for API calls |
| [jsonschema](https://python-jsonschema.readthedocs.io/) | Response schema validation |
| [allure-pytest](https://allurereport.org/docs/pytest/) | Generates Allure result files during runs |
| [GitHub Actions](https://github.com/features/actions) | CI pipeline on every push and pull request |

## Test Coverage

| File | Tests | What it verifies |
| --- | ---: | --- |
| `tests/test_auth.py` | 2 | Valid `admin` / `password123` credentials return `200` with a `token`; invalid credentials return no token. |
| `tests/test_booking_crud.py` | 5 | `POST /booking` creates a booking; `GET` returns it; `PUT` replaces it; `PATCH` updates one field without changing others; `DELETE` returns `201` and the booking then returns `404`. |
| `tests/test_schema.py` | 1 | The booking response matches `BOOKING_SCHEMA` — required fields, types and nested `checkin`/`checkout`. |
| `tests/test_negative.py` | 10 | Non-existent IDs (`-1`, `0`, `9999999`) return `404`; each missing required field returns `500`; a wrong field type returns `500`; `DELETE` without a token returns `403`. |
| **Total** | **18** | |

### Covered endpoints

| Endpoint | Method(s) | Coverage |
| --- | --- | --- |
| `/auth` | `POST` | Valid and invalid credentials |
| `/booking` | `POST` | Happy path, missing fields, wrong types |
| `/booking/{id}` | `GET` | Existing, non-existent, post-delete |
| `/booking/{id}` | `PUT` | Full update (authenticated) |
| `/booking/{id}` | `PATCH` | Partial update (authenticated) |
| `/booking/{id}` | `DELETE` | Authenticated and unauthenticated delete |

## Project Structure

```
Restful-Booker/
├── .github/
│   └── workflows/
│       └── main.yml              # CI: install deps, run pytest, upload Allure results
├── docs/
│   └── images/                   # Allure report screenshots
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
- Network access to `https://restful-booker.herokuapp.com` (tests run against the live public API)
- *(Optional, for local HTML reports)* [Allure Report 3](https://allurereport.org/docs/v3/install/) CLI, installed via npm: `npm install -g allure` (requires Node.js, no Java runtime). The Allure commands in this README target **Allure 3** (verified with `allure` 3.33.0).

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

# Verbose output
pytest -v

# Run one module
pytest tests/test_booking_crud.py

# Run one test
pytest tests/test_auth.py::test_valid_credentials_returns_token

# Select tests by keyword
pytest -k "booking and not schema"

# Run smoke tests (create + get booking)
pytest -m smoke

# Run regression tests (create + get + delete booking)
pytest -m regression

# Generate Allure result files
pytest --alluredir=allure-results
```

`pytest.ini` sets `testpaths = tests`, so plain `pytest` only collects tests in `tests/`. The `smoke` and `regression` markers are currently applied to `test_create_booking` and `test_get_booking` (`smoke` + `regression`) and `test_delete_booking` (`regression` only); the other tests are not marked yet.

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
| `token` | `session` | Authenticates once per run with `admin` / `password123` and returns the token. |
| `json_payload` | `function` | A fresh, valid booking payload (`Ashish Deshpande`, price `500`, deposit paid, `2026-10-11` → `2026-10-18`, breakfast). |
| `created_booking` | `function` | Creates a booking, yields its `bookingid`, then deletes it in teardown using the session token. |

`test_create_booking` also deletes its own booking at the end using the `token` fixture. The credentials and base URL are public demo values and are not secrets.

## Allure Reporting

`allure-pytest` writes raw result files when tests run. CI runs `pytest --alluredir=allure-results` and uploads the results as the **Allure-Report** artifact.

To view the report locally, install the Allure Report 3 CLI via npm (`npm install -g allure`) and run:

```bash
pytest --alluredir=allure-results
allure serve allure-results --open   # serve the interactive report and open it in the browser
# or generate a static HTML report:
allure generate allure-results --clean -o allure-report
```

These commands target **Allure 3** (verified with `allure` 3.33.0). Allure 3 requires Node.js, not Java, and `allure serve` starts the server without opening a browser unless `--open` is passed.

### Report Preview

![Allure report overview showing 18 of 18 tests passed](docs/images/allure-report-overview.png)

![Allure report test results list](docs/images/allure-report-test-results.png)

## Continuous Integration

The workflow in `.github/workflows/main.yml` runs on every `push` and `pull_request`:

1. Checks out the repository (`actions/checkout`).
2. Sets up Python 3.12 (`actions/setup-python`).
3. Installs dependencies from `requirements.txt`.
4. Runs `pytest --alluredir=allure-results`.
5. Uploads `allure-results` as the **Allure-Report** artifact, even if tests fail (`if: always()`).

CI depends on the availability and behaviour of the public API, so transient failures are possible.

## Notes & Known Limitations

- **Live, shared environment.** Tests create and delete real records on the public demo API, so results can be affected by network latency or other users' activity.
- **Loose server-side validation.** Restful Booker returns `500 Internal Server Error` (not `400`) for missing fields and wrong types. The negative tests assert this current behaviour.
- **Partial marker coverage.** Only the create, get and delete booking tests have `smoke`/`regression` markers; auth, schema, negative and PUT/PATCH tests are unmarked.
- **Tracked bytecode.** `__pycache__/*.pyc` files are committed and there is no `.gitignore`; they should be untracked and ignored.
- **No HTML report in CI.** CI uploads raw Allure results only; it does not generate or publish the HTML report.

## Roadmap

- Add `smoke` / `regression` markers to the remaining test modules and add `-m` pipeline stages.
- Move `BASE_URL` and credentials to environment variables.
- Add a `GET /booking` (list + filters) test module.
- Publish the Allure HTML report via GitHub Pages.
- Add `.gitignore` and remove committed `__pycache__` files.
- Add response-time assertions and a `pytest-html` summary for local feedback.
