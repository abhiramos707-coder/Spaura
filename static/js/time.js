document.addEventListener("DOMContentLoaded", () => {

    updateTimeContext();

});


function updateTimeContext() {

    const hour = new Date().getHours();

    let greeting;
    let period;

    if (hour >= 5 && hour < 12) {

        greeting = "Good Morning";
        period = "morning";

    } else if (hour >= 12 && hour < 17) {

        greeting = "Good Afternoon";
        period = "afternoon";

    } else if (hour >= 17 && hour < 21) {

        greeting = "Good Evening";
        period = "evening";

    } else {

        greeting = "Good Night";
        period = "night";

    }

    console.log("Time:", new Date().toLocaleTimeString());
    console.log("Time period:", period);
    console.log("Greeting:", greeting);

    const greetingElement =
        document.getElementById("greeting");

    if (greetingElement) {
        greetingElement.textContent = greeting;
    }

}