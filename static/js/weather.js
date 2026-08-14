document.addEventListener("DOMContentLoaded", () => {

    if (!navigator.geolocation) {

        showWeatherError(
            "Location is not supported by your browser."
        );

        return;
    }

    navigator.geolocation.getCurrentPosition(
        handleLocation,
        handleLocationError
    );

});


function handleLocation(position) {

    const latitude = position.coords.latitude;
    const longitude = position.coords.longitude;

    fetch(
        `/weather/?latitude=${latitude}&longitude=${longitude}`
    )

    .then(response => {

        if (!response.ok) {
            throw new Error("Weather request failed.");
        }

        return response.json();

    })

    .then(data => {

        console.log("Weather data:", data);

        displayWeather(data);

    })

    .catch(error => {

        console.error("Weather error:", error);

        showWeatherError(
            "Unable to load weather."
        );

    });

}


function displayWeather(data) {

    const current = data.current;

    if (!current) {
        showWeatherError("Weather data unavailable.");
        return;
    }


    // Temperature

    document.getElementById(
        "weather-temperature"
    ).textContent = Math.round(
        current.temperature_2m
    );


    // Feels like

    document.getElementById(
        "feels-like"
    ).textContent = Math.round(
        current.apparent_temperature
    );


    // Wind

    document.getElementById(
        "wind-speed"
    ).textContent = Math.round(
        current.wind_speed_10m
    );


    // Weather condition

    const weatherInfo = getWeatherInfo(
        current.weather_code
    );


    document.getElementById(
        "weather-condition"
    ).textContent = weatherInfo.condition;


    document.getElementById(
        "weather-icon"
    ).textContent = weatherInfo.icon;

}


function getWeatherInfo(code) {

    const weatherCodes = {

        0: {
            condition: "Clear sky",
            icon: "☀️"
        },

        1: {
            condition: "Mainly clear",
            icon: "🌤️"
        },

        2: {
            condition: "Partly cloudy",
            icon: "⛅"
        },

        3: {
            condition: "Overcast",
            icon: "☁️"
        },

        45: {
            condition: "Foggy",
            icon: "🌫️"
        },

        48: {
            condition: "Foggy",
            icon: "🌫️"
        },

        51: {
            condition: "Light drizzle",
            icon: "🌦️"
        },

        53: {
            condition: "Drizzle",
            icon: "🌦️"
        },

        55: {
            condition: "Heavy drizzle",
            icon: "🌧️"
        },

        61: {
            condition: "Light rain",
            icon: "🌦️"
        },

        63: {
            condition: "Rain",
            icon: "🌧️"
        },

        65: {
            condition: "Heavy rain",
            icon: "🌧️"
        },

        71: {
            condition: "Light snow",
            icon: "🌨️"
        },

        73: {
            condition: "Snow",
            icon: "❄️"
        },

        75: {
            condition: "Heavy snow",
            icon: "❄️"
        },

        80: {
            condition: "Rain showers",
            icon: "🌦️"
        },

        81: {
            condition: "Rain showers",
            icon: "🌧️"
        },

        82: {
            condition: "Heavy showers",
            icon: "⛈️"
        },

        95: {
            condition: "Thunderstorm",
            icon: "⛈️"
        },

        96: {
            condition: "Thunderstorm",
            icon: "⛈️"
        },

        99: {
            condition: "Heavy thunderstorm",
            icon: "⛈️"
        }

    };


    return weatherCodes[code] || {
        condition: "Unknown weather",
        icon: "🌤️"
    };

}


function handleLocationError(error) {

    let message = "Unable to detect location.";

    switch (error.code) {

        case error.PERMISSION_DENIED:
            message = "Location permission denied.";
            break;

        case error.POSITION_UNAVAILABLE:
            message = "Location unavailable.";
            break;

        case error.TIMEOUT:
            message = "Location request timed out.";
            break;

    }

    showWeatherError(message);

}


function showWeatherError(message) {

    const condition = document.getElementById(
        "weather-condition"
    );

    if (condition) {
        condition.textContent = message;
    }

}