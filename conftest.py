import requests,pytest

BASE_URL = "https://restful-booker.herokuapp.com"

@pytest.fixture(scope = "session")
def base_url():
    return BASE_URL

@pytest.fixture(scope = "session")
def token(base_url):
    response = requests.post(f"{base_url}/auth",timeout = 5.0,json = {"username": "admin","password" : "password123"})
    assert response.status_code == 200
    assert "token" in response.json()
    return response.json()['token']           #Verifying if token exists in reponse body

@pytest.fixture
def json_payload():
    return {
        "firstname" : "Ashish",
        "lastname" : "Deshpande",
        "totalprice" : 500,
        "depositpaid" : True,
        "bookingdates" : {
            "checkin" : "2026-10-11",
            "checkout" : "2026-10-18"
        },
        "additionalneeds" : "Breakfast"
    }


@pytest.fixture
def created_booking(base_url,json_payload,token):
    response = requests.post(f"{base_url}/booking",json=json_payload)
    assert response.status_code == 200
    booking_id = response.json()['bookingid']

    yield booking_id

    #Cleanup of resources to ensure tests stay independent
    #Delete requires token to perform
    requests.delete(f"{base_url}/booking/{booking_id}",headers={
        "Cookie" : f"token={token}"
    })