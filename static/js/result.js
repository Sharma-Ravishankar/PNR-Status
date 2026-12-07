
const savedData = sessionStorage.getItem("pnrResult");

if (!savedData) {

    window.location.replace("/");

} else {

    const data = JSON.parse(savedData);

    const fields = {
        pnr: data.pnr,
        journeyDate: data.journey_date,
        trainName: data.train_name,
        trainNumber: data.train_number,
        fromStation: data.from_station,
        toStation: data.to_station,
        departureTime: data.departure_time,
        arrivalTime: data.arrival_time,
        boardingStation: data.boarding_station,
        deboardingStation: data.deboarding_station,
        bookingStatus: data.booking_status,
        currentStatus: data.current_status
    };

    Object.entries(fields).forEach(([id, value]) => {

        const element = document.getElementById(id);

        if (element) {
            element.textContent = value || "Not available";
        }

    });

}
