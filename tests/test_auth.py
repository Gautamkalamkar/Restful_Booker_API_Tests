import requests

#Test for valid login credentials
def test_valid_credentials_returns_token(base_url):
    response = requests.post(f"{base_url}/auth",json = {"username" : "admin", "password" : "password123"})
    assert response.status_code == 200
    assert "token" in response.json()

#Test for invalid login credentials
def test_invalid_credentials_returns_no_token(base_url):
    response = requests.post(f"{base_url}/auth",json = {"username" : "admin", "password" : "wrong"})
    assert "token" not in response.json()