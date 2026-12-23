
function getBathValue() {
    var uiBathrooms = document.getElementsByName("uiBathrooms");

    for (var i = 0; i < uiBathrooms.length; i++) {
        if (uiBathrooms[i].checked) {
            return parseInt(uiBathrooms[i].value);
        }
    }

    return -1;
}

function getBHKValue() {
    var uiBHK = document.getElementsByName("uiBHK");

    for (var i = 0; i < uiBHK.length; i++) {
        if (uiBHK[i].checked) {
            return parseInt(uiBHK[i].value);
        }
    }

    return -1;
}

function onClickedEstimatePrice() {
    console.log("Estimate price button clicked");

    var sqft = document.getElementById("uiSqft");
    var bhk = getBHKValue();
    var bathrooms = getBathValue();
    var location = document.getElementById("uiLocations");
    var estPrice = document.getElementById("uiEstimatedPrice");

    // Validate inputs
    if (!sqft.value || parseFloat(sqft.value) <= 0) {
        alert("Please enter a valid square feet value");
        return;
    }

    if (bhk === -1) {
        alert("Please select BHK");
        return;
    }

    if (bathrooms === -1) {
        alert("Please select bathrooms");
        return;
    }

    if (!location.value) {
        alert("Please select a location");
        return;
    }

    var url = "http://127.0.0.1:5000/predict_home_price";

    $.post(url, {
        total_sqft: parseFloat(sqft.value),
        bhk: bhk,
        bath: bathrooms,
        location: location.value
    })
    .done(function(data) {
        console.log(data);

        estPrice.innerHTML =
            "<h2>" + data.estimated_price + " Lakh</h2>";
    })
    .fail(function(xhr) {
        console.error("Prediction error:", xhr.responseText);
        alert("Unable to estimate price. Check Flask server.");
    });
}

function onPageLoad() {
    console.log("Page loaded");

    var url = "http://127.0.0.1:5000/get_location_names";

    $.get(url, function(data) {
        console.log("Location data received:", data);

        var uiLocations = $("#uiLocations");
        uiLocations.empty();

        uiLocations.append(
            new Option("Select Location", "")
        );

        data.locations.forEach(function(location) {
            uiLocations.append(new Option(location, location));
        });

    }).fail(function(xhr) {
        console.error("Location loading error:", xhr.responseText);
        alert("Unable to load locations. Check Flask server.");
    });
}

window.onload = onPageLoad;
