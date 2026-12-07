
from flask import Flask, render_template, request, jsonify
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# RapidAPI configuration
API_URL = os.getenv("PNR_API_URL")
API_KEY = os.getenv("PNR_API_KEY")
API_HOST = os.getenv("PNR_API_HOST")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/result")
def result():
    return render_template("result.html")


@app.route("/check-pnr", methods=["POST"])
def check_pnr():

    data = request.get_json(silent=True) or {}
    pnr = str(data.get("pnr", "")).strip()

    # Validate PNR
    if not pnr.isdigit() or len(pnr) != 10:
        return jsonify({
            "error": "Enter a valid 10-digit PNR number."
        }), 400

    # Validate API configuration
    if not all([API_URL, API_KEY, API_HOST]):
        return jsonify({
            "error": "API configuration missing. Check your .env file."
        }), 503

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": API_HOST
    }

    try:
        endpoint = f"{API_URL.rstrip('/')}/{pnr}"

        response = requests.get(
            endpoint,
            headers=headers,
            timeout=25
        )

        print("API STATUS:", response.status_code)
        print("API RESPONSE:", response.text[:2000])

        response.raise_for_status()

        api_data = response.json()

        if not isinstance(api_data, dict):
            return jsonify({
                "error": "Invalid API response format."
            }), 502

        # Handle API errors
        if api_data.get("success") is False:
            return jsonify({
                "error": api_data.get(
                    "message", "Unable to fetch PNR status."
                )
            }), 502

        if api_data.get("error") or api_data.get("status") is False:
            return jsonify({
                "error": api_data.get(
                    "message",
                    str(api_data.get("error", "Unable to fetch PNR status"))
                )
            }), 502

        # Extract actual result
        result = api_data.get("data", api_data)

        if isinstance(result, list):
            result = result[0] if result else {}

        if not isinstance(result, dict):
            return jsonify({
                "error": "Invalid PNR data received."
            }), 502

        # Passenger details
        passengers = (
            result.get("passengerList")
            or result.get("passengers")
            or result.get("passenger_info")
            or []
        )

        if isinstance(passengers, dict):
            passengers = list(passengers.values())

        passenger_details = []

        for passenger in passengers:
            if not isinstance(passenger, dict):
                continue

            passenger_details.append({
                "booking_status": (
                    passenger.get("bookingStatusDetails")
                    or passenger.get("booking_status_details")
                    or passenger.get("booking_status")
                    or passenger.get("bookingStatus")
                    or passenger.get("BookingStatus")
                    or "Not available"
                ),
                "current_status": (
                    passenger.get("currentStatusDetails")
                    or passenger.get("current_status_details")
                    or passenger.get("current_status")
                    or passenger.get("currentStatus")
                    or passenger.get("CurrentStatus")
                    or "Not available"
                )
            })

        # Prepare frontend response
        final_result = {
            "pnr": pnr,

            "train_name": (
                result.get("train_name")
                or result.get("trainName")
                or "Not available"
            ),

            "train_number": (
                result.get("train_number")
                or result.get("trainNumber")
                or result.get("train_no")
                or "Not available"
            ),

            "from_station": (
                result.get("from_station")
                or result.get("fromStation")
                or result.get("sourceStation")
                or result.get("boardingPoint")
                or "Not available"
            ),

            "to_station": (
                result.get("to_station")
                or result.get("toStation")
                or result.get("destinationStation")
                or result.get("destination")
                or "Not available"
            ),

            "boarding_station": (
                result.get("boarding_station")
                or result.get("boardingStation")
                or result.get("boardingPoint")
                or "Not available"
            ),

            "deboarding_station": (
                result.get("reservation_upto")
                or result.get("reservationUpto")
                or "Not available"
            ),

            "departure_time": (
                result.get("departure_time")
                or result.get("departureTime")
                or "Not available"
            ),

            "arrival_time": (
                result.get("arrival_time")
                or result.get("arrivalTime")
                or "Not available"
            ),

            "journey_date": (
                result.get("journey_date")
                or result.get("journeyDate")
                or result.get("dateOfJourney")
                or "Not available"
            ),

            "booking_status": (
                passenger_details[0]["booking_status"]
                if passenger_details
                else result.get("booking_status", "Not available")
            ),

            "current_status": (
                passenger_details[0]["current_status"]
                if passenger_details
                else result.get("current_status", "Not available")
            ),

            "passengers": passenger_details,

            "chart_status": (
                result.get("chart_status")
                or result.get("chartStatus")
                or "Not available"
            )
        }

        return jsonify(final_result), 200

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "API request timed out. Please try again."
        }), 504

    except requests.exceptions.HTTPError as e:

        status = (
            e.response.status_code
            if e.response is not None else 502
        )

        details = (
            e.response.text[:1000]
            if e.response is not None else str(e)
        )

        print("HTTP ERROR:", status)
        print("ERROR DETAILS:", details)

        return jsonify({
            "error": "Railway API request failed.",
            "status_code": status,
            "details": details
        }), 502

    except requests.exceptions.RequestException as e:
        print("REQUEST ERROR:", str(e))

        return jsonify({
            "error": "Unable to connect to Railway API."
        }), 502

    except ValueError:
        return jsonify({
            "error": "Railway API returned invalid JSON."
        }), 502

    except Exception:
        app.logger.exception("Unexpected server error")

        return jsonify({
            "error": "Unexpected server error."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
