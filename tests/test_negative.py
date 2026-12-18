import requests
import pytest

#Getting Invalid booking IDs
@pytest.mark.parametrize("booking_id",[-1,0,9999999])
def test_non_existent_bookings(booking_id,base_url):
    response = requests.get(f"{base_url}/booking/{booking_id}")

    assert response.status_code == 404
    assert response.text == "Not Found"


#Create a new booking with missing fields
#Here additionalneeds is an optional field in the request body
@pytest.mark.parametrize("missing_fields",["firstname","lastname","totalprice","depositpaid","bookingdates"])
def test_create_booking_with_missing_fields(missing_fields,base_url,json_payload):

    del json_payload[missing_fields]

    response = requests.post(f"{base_url}/booking",json=json_payload)

    assert response.status_code == 500
    assert response.text == "Internal Server Error"


#Creating bookings with wrong data types of fields
def test_create_booking_with_wrong_types(base_url,json_payload):

    json_payload['firstname'] = 5

    response = requests.post(f"{base_url}/booking",json=json_payload)

    assert response.status_code == 500
    assert response.text == "Internal Server Error"


#Deleting a booking without a token in the header
def test_delete_booking_without_token(base_url,created_booking):

    response = requests.delete(f"{base_url}/booking/{created_booking}")

    assert response.status_code == 403
    
