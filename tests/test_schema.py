import requests
from jsonschema import validate

BOOKING_SCHEMA = {
    "type" : "object",
    "required" : ["firstname","lastname","totalprice","bookingdates"],
    "properties" : {
        "firstname" : {"type" : "string"},
        "lastname" : {"type" : "string"},
        "totalprice" : {"type" : "integer"},
        "depositpaid" : {"type" : "boolean"},
        "bookingdates" : {
            "type" : "object",
            "required" : ["checkin","checkout"],
            "properties" : {
                "checkin" : {"type" : "string"},
                "checkout" : {"type" : "string"}
            }
        }
    }
}


def test_booking_matches_schema(base_url,created_booking):
    response = requests.get(f"{base_url}/booking/{created_booking}")
    validate(instance=response.json(),schema=BOOKING_SCHEMA)