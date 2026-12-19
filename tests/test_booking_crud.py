import requests
import pytest

#Creating a booking
@pytest.mark.smoke
@pytest.mark.regression
def test_create_booking(base_url,json_payload,token):
    response = requests.post(f"{base_url}/booking",json=json_payload)

    
    data = response.json()
    assert response.status_code == 200
    assert "bookingid" in response.json()
    assert isinstance(data['booking']["lastname"],str)

    #Cleaning up the records (teardown operation)
    requests.delete(f"{base_url}/booking/{data['bookingid']}",headers={
            "Cookie" : f"token={token}"
        })


#Fetching a booking
@pytest.mark.smoke
@pytest.mark.regression
def test_get_booking(base_url,created_booking,json_payload):
    response = requests.get(f"{base_url}/booking/{created_booking}")


    assert response.status_code == 200
    assert response.json()["lastname"] == json_payload["lastname"]

#Updating a booking using Put
def test_update_booking(base_url,created_booking,json_payload,token):
    json_payload['lastname'] = "Shinde"


    response = requests.put(f"{base_url}/booking/{created_booking}",json=json_payload,headers= {
        "Cookie" : f"token={token}"
    })

    assert response.status_code == 200

    data = response.json()
    assert data['lastname'] == json_payload['lastname']



#Partially Updating a booking using Patch
def test_update_booking_patch(base_url,token,created_booking,json_payload):
    response = requests.patch(f"{base_url}/booking/{created_booking}",json = {'lastname' : 'Sakhare'},headers = {
        "Cookie" : f"token={token}"
    })

    assert response.status_code == 200
    data = response.json()

    assert data['lastname'] == 'Sakhare'
    assert data['firstname'] == json_payload['firstname']           #Verify if other fields remain unchanged


#Deleting a booking and verifying the same
@pytest.mark.regression
def test_delete_booking(base_url,token,created_booking):
    response = requests.delete(f"{base_url}/booking/{created_booking}",headers={
        "Cookie" : f"token={token}"
    })

    assert response.status_code == 201

    #Verify Deletion by fetching the deleted booking resource
    get_response = requests.get(f"{base_url}/booking/{created_booking}")
    assert get_response.status_code == 404
